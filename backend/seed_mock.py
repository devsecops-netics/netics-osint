"""
Seed de menciones mock para pruebas sin X API.
Inserta menciones realistas directamente en MongoDB.

Uso:
    python seed_mock.py
    python seed_mock.py --count 50
    python seed_mock.py --keyword "mi empresa"
"""
import asyncio
import argparse
import random
from datetime import datetime, timedelta, timezone

from motor.motor_asyncio import AsyncIOMotorClient

MONGO_URL = "mongodb://localhost:27017"
DB_NAME = "netics_osint"

# plantillas de menciones por sentimiento
TEMPLATES = {
    "negative": [
        "El soporte de {kw} tardó 3 días en responder. Inaceptable.",
        "Tuve problemas graves con {kw}, nadie se hace responsable.",
        "¿Alguien más tuvo malos resultados con {kw}? Decepcionante.",
        "El servicio de {kw} dejó mucho que desear esta semana.",
        "Licitación adjudicada a {kw} otra vez. Siempre los mismos.",
        "{kw} cobró de más y el servicio fue mediocre. No los recomiendo.",
        "Corte de servicio sin aviso de {kw}. Afectó toda nuestra operación.",
    ],
    "positive": [
        "Excelente trabajo del equipo de {kw} en el proyecto de infraestructura.",
        "{kw} resolvió nuestro problema en menos de una hora. Muy profesionales.",
        "La presentación de {kw} en el seminario fue la mejor del evento.",
        "Recomiendo ampliamente a {kw} para proyectos de ciberseguridad.",
        "Llevamos 2 años con {kw} y cero incidentes. Top.",
        "El equipo de {kw} entregó antes del plazo. Muy buena experiencia.",
        "{kw} implementó la solución perfectamente. Gracias al equipo.",
    ],
    "neutral": [
        "¿Alguien ha trabajado con {kw} para proyectos municipales? Busco referencias.",
        "{kw} va a presentar en el congreso de TI de la próxima semana.",
        "Comparando propuestas de {kw} vs otros proveedores. ¿Opiniones?",
        "¿Cuál es el proceso de contratación con {kw}? Estamos evaluando.",
        "Vi que {kw} publicó nuevas vacantes. ¿Alguien sabe cómo es trabajar ahí?",
        "{kw} tiene una nueva oferta de servicios cloud. Interesante.",
        "Leyendo el caso de estudio de {kw}. Números interesantes.",
    ],
}

PLATFORMS = ["x", "linkedin", "facebook"]
PLATFORM_WEIGHTS = [0.6, 0.27, 0.13]  # distribución realista

AUTHORS = [
    ("@infratech_cl", "InfraTech Chile", 4200),
    ("@ciso_gonzalez", "María González", 1800),
    ("@ti_municipios", "TI Sector Público", 920),
    ("@transparencia_cl", "Transparencia CL", 8100),
    ("@devops_latam", "DevOps Latam", 3300),
    ("@securitychile", "Security Chile", 2700),
    ("@red_empresarial", "Red Empresarial", 560),
    ("@proyectos_tic", "Proyectos TIC Gov", 430),
    ("@sysadmin_cl", "SysAdmin Chile", 1100),
    ("@cloud_latam", "Cloud Latam", 2200),
]


def make_mention(keyword: str, sentiment: str, offset_hours: int) -> dict:
    template = random.choice(TEMPLATES[sentiment])
    text = template.format(kw=keyword)
    author_handle, author_name, followers = random.choice(AUTHORS)
    platform = random.choices(PLATFORMS, weights=PLATFORM_WEIGHTS)[0]

    published = datetime.now(timezone.utc) - timedelta(
        hours=offset_hours, minutes=random.randint(0, 59)
    )

    ext_id = f"mock_{keyword.replace(' ', '_')}_{sentiment}_{offset_hours}_{random.randint(1000, 9999)}"

    return {
        "external_id": ext_id,
        "platform": platform,
        "text": text,
        "author_handle": author_handle,
        "author_name": author_name,
        "author_followers": followers,
        "url": f"https://x.com/{author_handle.lstrip('@')}/status/{random.randint(10**17, 10**18)}",
        "published_at": published,
        "collected_at": published + timedelta(minutes=random.randint(1, 15)),
        "sentiment": None,
        "intent": None,
        "ai_summary": None,
        "ai_action": None,
        "keywords_matched": [keyword],
        "impressions": random.randint(50, 2000) if platform == "x" else None,
        "engagement": random.randint(1, 80),
        "processed": False,
    }


async def seed(keywords: list[str], count: int) -> None:
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]

    # asegurar keywords en BD
    for kw in keywords:
        await db["keywords"].update_one(
            {"keyword": kw},
            {"$setOnInsert": {
                "keyword": kw,
                "active": True,
                "platforms": ["x", "linkedin", "facebook"],
                "created_at": datetime.now(timezone.utc),
            }},
            upsert=True,
        )
    print(f"Keywords registradas: {keywords}")

    # distribucion sentimiento: 15% neg, 35% pos, 50% neutro
    sentiments = (
        ["negative"] * max(1, int(count * 0.15))
        + ["positive"] * max(1, int(count * 0.35))
        + ["neutral"] * max(1, int(count * 0.50))
    )
    random.shuffle(sentiments)
    sentiments = sentiments[:count]

    inserted = 0
    for i, sentiment in enumerate(sentiments):
        keyword = random.choice(keywords)
        doc = make_mention(keyword, sentiment, offset_hours=random.randint(0, 72))
        await db["mentions"].update_one(
            {"external_id": doc["external_id"]},
            {"$setOnInsert": doc},
            upsert=True,
        )
        inserted += 1

    print(f"Menciones insertadas: {inserted}")
    print(f"  negativas : {sentiments.count('negative')}")
    print(f"  positivas : {sentiments.count('positive')}")
    print(f"  neutras   : {sentiments.count('neutral')}")
    print()
    print("Siguiente paso: make collect-analyze")

    client.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed de menciones mock")
    parser.add_argument("--count", type=int, default=30, help="Número de menciones (default 30)")
    parser.add_argument("--keyword", type=str, default=None, help="Keyword a usar (default: pide interactivo)")
    args = parser.parse_args()

    if args.keyword:
        kws = [args.keyword]
    else:
        raw = input("Keywords a monitorear (separadas por coma): ")
        kws = [k.strip() for k in raw.split(",") if k.strip()]
        if not kws:
            print("Necesitas al menos una keyword.")
            exit(1)

    asyncio.run(seed(kws, args.count))
