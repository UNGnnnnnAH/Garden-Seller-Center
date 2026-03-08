from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, status

from app.repositories.product_repository import ProductRepository
from app.schemas.product import (
    ProductCreateSchema,
    ProductListResponseSchema,
    ProductResponseSchema,
    ProductStatus,
    ProductUpdateSchema,
    SmartPricingRequestSchema,
    SmartPricingResultSchema,
)


class ProductService:
    def __init__(self, product_repository: ProductRepository) -> None:
        self.product_repository = product_repository

    async def create_product(self, payload: ProductCreateSchema) -> ProductResponseSchema:
        self._validate_sku_uniqueness(payload)
        product_document = self._prepare_product_document(payload)
        created_document = await self.product_repository.create(product_document)
        return self._serialize_product(created_document)

    async def get_product_by_id(self, product_id: str) -> ProductResponseSchema:
        document = await self.product_repository.find_by_id(product_id)
        if document is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
        return self._serialize_product(document)

    async def list_products(self, page: int = 1, page_size: int = 20, keyword: str | None = None, status: str | None = None) -> ProductListResponseSchema:
        await self.product_repository.seed_demo_products()
        normalized_page = max(page, 1)
        normalized_page_size = min(max(page_size, 1), 100)
        skip = (normalized_page - 1) * normalized_page_size
        documents, total = await self.product_repository.list_products(skip=skip, limit=normalized_page_size, keyword=keyword, status=status)
        items = [self._serialize_product(document) for document in documents]
        return ProductListResponseSchema(items=items, total=total)

    async def update_product(self, product_id: str, payload: ProductUpdateSchema) -> ProductResponseSchema:
        updates = {key: value for key, value in payload.model_dump(mode="python").items() if value is not None}
        if "skus" in updates:
            updates["skus"] = self._normalize_skus(updates["skus"])
        if not updates:
            existing = await self.product_repository.find_by_id(product_id)
            if existing is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
            return self._serialize_product(existing)
        updated_document = await self.product_repository.update_product(product_id, updates)
        if updated_document is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
        return self._serialize_product(updated_document)

    async def publish_product(self, product_id: str) -> ProductResponseSchema:
        updated_document = await self.product_repository.update_product(product_id, {"status": ProductStatus.ACTIVE.value})
        if updated_document is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
        return self._serialize_product(updated_document)

    async def remove_media(self, product_id: str, media_url: str) -> ProductResponseSchema:
        product = await self.product_repository.find_by_id(product_id)
        if product is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
        medias = [media for media in product.get("medias", []) if media.get("url") != media_url]
        updated_document = await self.product_repository.update_product(product_id, {"medias": medias})
        if updated_document is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
        return self._serialize_product(updated_document)

    async def reorder_media(self, product_id: str, media_urls: list[str]) -> ProductResponseSchema:
        product = await self.product_repository.find_by_id(product_id)
        if product is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
        media_map = {media["url"]: media for media in product.get("medias", [])}
        medias = []
        for index, url in enumerate(media_urls):
            media = media_map.get(url)
            if media is None:
                continue
            medias.append({**media, "sort_order": index})
        updated_document = await self.product_repository.update_product(product_id, {"medias": medias})
        if updated_document is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
        return self._serialize_product(updated_document)

    async def smart_adjust_price(self, payload: SmartPricingRequestSchema) -> SmartPricingResultSchema:
        product = await self.product_repository.find_by_id(payload.product_id)
        if product is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
        sku = next((item for item in product["skus"] if item["sku_id"] == payload.sku_id), None)
        if sku is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="SKU not found.")

        original_price = Decimal(str(sku["price"]))
        old_discount_price = Decimal(str(sku["discount_price"])) if sku.get("discount_price") is not None else None
        competitor_price = payload.competitor.competitor_price

        if payload.competitor.confidence_score < 0.6:
            return SmartPricingResultSchema(
                product_id=payload.product_id,
                sku_id=payload.sku_id,
                original_price=original_price,
                old_discount_price=old_discount_price,
                new_discount_price=old_discount_price or original_price,
                competitor_price=competitor_price,
                applied=False,
                adjustment_reason="Competitor insight confidence below threshold; no update applied.",
            )

        candidate_price = competitor_price - Decimal("0.50")
        floor_price = (original_price * Decimal(str(payload.floor_discount_rate))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        bounded_price = max(candidate_price, floor_price)
        new_discount_price = min(bounded_price, original_price).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        adjustment_reason = (
            f"Auto pricing via Agent: competitor={payload.competitor.competitor_name}, "
            f"confidence={payload.competitor.confidence_score:.2f}, competitor_price={competitor_price}"
        )

        updated_product = await self.product_repository.update_discount_price(
            product_id=payload.product_id,
            sku_id=payload.sku_id,
            discount_price=float(new_discount_price),
            adjustment_reason=adjustment_reason,
        )
        if updated_product is None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Failed to update SKU price.")

        return SmartPricingResultSchema(
            product_id=payload.product_id,
            sku_id=payload.sku_id,
            original_price=original_price,
            old_discount_price=old_discount_price,
            new_discount_price=new_discount_price,
            competitor_price=competitor_price,
            applied=True,
            adjustment_reason=adjustment_reason,
        )

    def build_rag_case_payload(self, question: str, customer_id: str | None = None) -> dict[str, str | None]:
        return {"customer_id": customer_id, "question": question.strip(), "status": "PENDING_RAG_CLASSIFICATION"}

    def save_uploaded_files(self, files: list[tuple[str, bytes]]) -> list[dict]:
        upload_dir = Path("static/uploads/products")
        upload_dir.mkdir(parents=True, exist_ok=True)
        medias: list[dict] = []
        for original_name, content in files:
            suffix = Path(original_name).suffix or ".png"
            stored_name = f"{uuid4().hex}{suffix}"
            file_path = upload_dir / stored_name
            file_path.write_bytes(content)
            medias.append({"url": f"/static/uploads/products/{stored_name}", "media_type": "image", "alt_text": original_name, "sort_order": len(medias)})
        return medias

    def _validate_sku_uniqueness(self, payload: ProductCreateSchema) -> None:
        sku_ids = [sku.sku_id for sku in payload.skus]
        if len(sku_ids) != len(set(sku_ids)):
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Duplicate sku_id detected within the same product.")

    def _prepare_product_document(self, payload: ProductCreateSchema) -> dict:
        document = payload.model_dump(mode="python")
        document["skus"] = self._normalize_skus(document["skus"])
        return document

    def _normalize_skus(self, skus: list[dict]) -> list[dict]:
        for sku in skus:
            sku["price"] = float(sku["price"])
            if sku.get("discount_price") is not None:
                sku["discount_price"] = float(sku["discount_price"])
            if sku.get("cost_price") is not None:
                sku["cost_price"] = float(sku["cost_price"])
        return skus

    def _serialize_product(self, document: dict) -> ProductResponseSchema:
        serialized = {
            "id": str(document["_id"]),
            "name": document["name"],
            "subtitle": document.get("subtitle"),
            "product_kind": document["product_kind"],
            "category": document["category"],
            "brand": document.get("brand"),
            "status": document["status"],
            "tags": document.get("tags", []),
            "description": document.get("description"),
            "dynamic_attributes": document.get("dynamic_attributes", {}),
            "medias": document.get("medias", []),
            "skus": document.get("skus", []),
            "bundle_items": document.get("bundle_items", []),
            "created_at": document["created_at"],
            "updated_at": document["updated_at"],
        }
        return ProductResponseSchema.model_validate(serialized)
