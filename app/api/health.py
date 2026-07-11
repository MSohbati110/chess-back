from fastapi import APIRouter

router = APIRouter(prefix="/health")


@router.get("/")
async def liveness():
  return {"status": "alive"}
