from fastapi import APIRouter, Depends, HTTPException
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId

from app.core.database import get_db
from app.models.mention import KeywordModel
from app.schemas.mention import KeywordCreate, KeywordOut

router = APIRouter(prefix="/keywords", tags=["keywords"])


@router.get("", response_model=list[KeywordOut])
async def list_keywords(db: AsyncIOMotorDatabase = Depends(get_db)):
    docs = await db["keywords"].find().to_list(100)
    return [KeywordOut(id=str(d["_id"]), **{k: v for k, v in d.items() if k != "_id"}) for d in docs]


@router.post("", response_model=KeywordOut, status_code=201)
async def create_keyword(body: KeywordCreate, db: AsyncIOMotorDatabase = Depends(get_db)):
    existing = await db["keywords"].find_one({"keyword": body.keyword})
    if existing:
        raise HTTPException(status_code=409, detail="Keyword ya existe")
    model = KeywordModel(keyword=body.keyword, platforms=body.platforms)
    doc = model.model_dump(exclude={"id"}, by_alias=False)
    result = await db["keywords"].insert_one(doc)
    doc["id"] = str(result.inserted_id)
    return KeywordOut(**doc)


@router.delete("/{keyword_id}", status_code=204)
async def delete_keyword(keyword_id: str, db: AsyncIOMotorDatabase = Depends(get_db)):
    result = await db["keywords"].delete_one({"_id": ObjectId(keyword_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Keyword no encontrada")


@router.patch("/{keyword_id}/toggle", response_model=KeywordOut)
async def toggle_keyword(keyword_id: str, db: AsyncIOMotorDatabase = Depends(get_db)):
    doc = await db["keywords"].find_one({"_id": ObjectId(keyword_id)})
    if not doc:
        raise HTTPException(status_code=404, detail="Keyword no encontrada")
    new_state = not doc["active"]
    await db["keywords"].update_one(
        {"_id": ObjectId(keyword_id)}, {"$set": {"active": new_state}}
    )
    doc["active"] = new_state
    return KeywordOut(id=str(doc["_id"]), **{k: v for k, v in doc.items() if k != "_id"})
