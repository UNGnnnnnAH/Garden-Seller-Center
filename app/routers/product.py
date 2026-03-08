from __future__ import annotations

from fastapi import APIRouter, Depends, File, UploadFile, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from pydantic import BaseModel, Field

from app.core.database import mongo_manager
from app.core.response import ApiResponse, success_response
from app.core.security import CurrentUser, require_permissions
from app.repositories.product_repository import ProductRepository
from app.schemas.product import (
    ProductCreateSchema,
    ProductListResponseSchema,
    ProductResponseSchema,
    ProductUpdateSchema,
    ProductUploadResponseSchema,
    SmartPricingRequestSchema,
    SmartPricingResultSchema,
)
from app.services.product_service import ProductService

router = APIRouter(prefix="/products", tags=["Products"])


class RagCaseRequestSchema(BaseModel):
    question: str = Field(..., min_length=5)
    customer_id: str | None = None


class ProductMediaDeleteSchema(BaseModel):
    media_url: str


class ProductMediaReorderSchema(BaseModel):
    media_urls: list[str]


def get_database() -> AsyncIOMotorDatabase:
    return mongo_manager.get_database()


def get_product_service(database: AsyncIOMotorDatabase = Depends(get_database)) -> ProductService:
    return ProductService(ProductRepository(database))


@router.post("", response_model=ApiResponse[ProductResponseSchema], status_code=status.HTTP_201_CREATED)
async def create_product(
    payload: ProductCreateSchema,
    _: CurrentUser = Depends(require_permissions("product:create")),
    product_service: ProductService = Depends(get_product_service),
) -> ApiResponse[ProductResponseSchema]:
    return success_response(await product_service.create_product(payload), message="Product created successfully.")


@router.get("", response_model=ApiResponse[ProductListResponseSchema], status_code=status.HTTP_200_OK)
async def list_products(
    page: int = 1,
    page_size: int = 20,
    keyword: str | None = None,
    status: str | None = None,
    _: CurrentUser = Depends(require_permissions("product:view")),
    product_service: ProductService = Depends(get_product_service),
) -> ApiResponse[ProductListResponseSchema]:
    return success_response(await product_service.list_products(page=page, page_size=page_size, keyword=keyword, status=status))


@router.get("/{product_id}", response_model=ApiResponse[ProductResponseSchema], status_code=status.HTTP_200_OK)
async def get_product(
    product_id: str,
    _: CurrentUser = Depends(require_permissions("product:view")),
    product_service: ProductService = Depends(get_product_service),
) -> ApiResponse[ProductResponseSchema]:
    return success_response(await product_service.get_product_by_id(product_id))


@router.patch("/{product_id}", response_model=ApiResponse[ProductResponseSchema], status_code=status.HTTP_200_OK)
async def update_product(
    product_id: str,
    payload: ProductUpdateSchema,
    _: CurrentUser = Depends(require_permissions("product:edit")),
    product_service: ProductService = Depends(get_product_service),
) -> ApiResponse[ProductResponseSchema]:
    return success_response(await product_service.update_product(product_id, payload), message="Product updated successfully.")


@router.post("/{product_id}/publish", response_model=ApiResponse[ProductResponseSchema], status_code=status.HTTP_200_OK)
async def publish_product(
    product_id: str,
    _: CurrentUser = Depends(require_permissions("product:publish")),
    product_service: ProductService = Depends(get_product_service),
) -> ApiResponse[ProductResponseSchema]:
    return success_response(await product_service.publish_product(product_id), message="Product published successfully.")


@router.post("/smart-pricing", response_model=ApiResponse[SmartPricingResultSchema], status_code=status.HTTP_200_OK)
async def smart_pricing(
    payload: SmartPricingRequestSchema,
    _: CurrentUser = Depends(require_permissions("pricing:adjust")),
    product_service: ProductService = Depends(get_product_service),
) -> ApiResponse[SmartPricingResultSchema]:
    return success_response(await product_service.smart_adjust_price(payload), message="Smart pricing executed.")


@router.post("/after-sales/rag-case", response_model=ApiResponse[dict[str, str | None]], status_code=status.HTTP_202_ACCEPTED)
async def submit_after_sales_rag_case(
    payload: RagCaseRequestSchema,
    _: CurrentUser = Depends(require_permissions("order:view")),
    product_service: ProductService = Depends(get_product_service),
) -> ApiResponse[dict[str, str | None]]:
    rag_payload = product_service.build_rag_case_payload(payload.question, customer_id=payload.customer_id)
    return success_response(rag_payload, message="After-sales case accepted for RAG processing.")


@router.post("/upload-images", response_model=ApiResponse[ProductUploadResponseSchema], status_code=status.HTTP_201_CREATED)
async def upload_product_images(
    files: list[UploadFile] = File(...),
    _: CurrentUser = Depends(require_permissions("product:edit")),
    product_service: ProductService = Depends(get_product_service),
) -> ApiResponse[ProductUploadResponseSchema]:
    file_payloads = [(file.filename or "image.png", await file.read()) for file in files]
    medias = product_service.save_uploaded_files(file_payloads)
    return success_response(ProductUploadResponseSchema(files=medias), message="Images uploaded successfully.")


@router.delete("/{product_id}/media", response_model=ApiResponse[ProductResponseSchema], status_code=status.HTTP_200_OK)
async def delete_product_media(
    product_id: str,
    payload: ProductMediaDeleteSchema,
    _: CurrentUser = Depends(require_permissions("product:edit")),
    product_service: ProductService = Depends(get_product_service),
) -> ApiResponse[ProductResponseSchema]:
    return success_response(await product_service.remove_media(product_id, payload.media_url), message="Product media removed.")


@router.put("/{product_id}/media/reorder", response_model=ApiResponse[ProductResponseSchema], status_code=status.HTTP_200_OK)
async def reorder_product_media(
    product_id: str,
    payload: ProductMediaReorderSchema,
    _: CurrentUser = Depends(require_permissions("product:edit")),
    product_service: ProductService = Depends(get_product_service),
) -> ApiResponse[ProductResponseSchema]:
    return success_response(await product_service.reorder_media(product_id, payload.media_urls), message="Product media reordered.")
