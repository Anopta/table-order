import uuid

import aioboto3

from app.config import settings

_session = aioboto3.Session()

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}
PRESIGNED_URL_EXPIRY = 300  # 5 minutes
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB


async def generate_presigned_upload_url(
    store_id: int, filename: str, content_type: str
) -> dict[str, str]:
    if content_type not in ALLOWED_IMAGE_TYPES:
        from app.common.exceptions import ValidationError

        raise ValidationError(
            f"Invalid content type: {content_type}. "
            f"Allowed: {', '.join(ALLOWED_IMAGE_TYPES)}"
        )

    extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else "jpg"
    key = f"{store_id}/menu/{uuid.uuid4()}.{extension}"

    async with _session.client("s3", region_name=settings.s3_region) as client:
        upload_url = await client.generate_presigned_url(
            "put_object",
            Params={
                "Bucket": settings.s3_bucket_name,
                "Key": key,
                "ContentType": content_type,
            },
            ExpiresIn=PRESIGNED_URL_EXPIRY,
        )

    image_url = (
        f"https://{settings.s3_bucket_name}.s3.{settings.s3_region}"
        f".amazonaws.com/{key}"
    )
    return {"upload_url": upload_url, "image_url": image_url}


async def check_s3_health() -> bool:
    try:
        async with _session.client("s3", region_name=settings.s3_region) as client:
            await client.head_bucket(Bucket=settings.s3_bucket_name)
        return True
    except Exception:
        return False
