"""SQLite creative memory. Rejected ideas stay visible and are not recycled."""

from __future__ import annotations

import json
import os
import re
import sqlite3
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Optional

from marketing.paths import DATA_DIR

DEFAULT_DB = os.path.join(DATA_DIR, "cinematic", "creative_memory.sqlite")

REJECTED_SEEDS = [
    {
        "concept_id": "rej-train-station",
        "title": "Sacred Ground train station",
        "family": "rejected-environment",
        "category": "ordinary-environment",
        "visual_mechanism": "train-station",
        "environment": "train station",
        "rejection_reason": "Founder rejected train stations as a default morning habit.",
        "tokens": "train station platform timetable ordinary architecture",
    },
    {
        "concept_id": "rej-lost-and-found",
        "title": "Lost and Found",
        "family": "rejected-environment",
        "category": "ordinary-counter",
        "visual_mechanism": "lost-and-found-counter",
        "environment": "counter lamps folded blankets",
        "rejection_reason": "Founder rejected lost and found, counters, lamps, and unrelated interiors.",
        "tokens": "lost found counter lamp blanket retrieval department ordinary interior",
    },
    {
        "concept_id": "rej-vending",
        "title": "Metaphysical vending machine",
        "family": "rejected-environment",
        "category": "ordinary-machine",
        "visual_mechanism": "vending-machine",
        "environment": "vending machine",
        "rejection_reason": "Founder rejected the metaphysical vending machine.",
        "tokens": "vending machine snack dispenser ordinary retail machine",
    },
    {
        "concept_id": "rej-fountain",
        "title": "Fountain",
        "family": "rejected-environment",
        "category": "ordinary-environment",
        "visual_mechanism": "fountain",
        "environment": "fountain",
        "rejection_reason": "Founder rejected unrelated fountains.",
        "tokens": "fountain plaza water feature ordinary courtyard",
    },
    {
        "concept_id": "rej-antique-counter",
        "title": "Antique counter",
        "family": "rejected-environment",
        "category": "ordinary-counter",
        "visual_mechanism": "antique-counter",
        "environment": "antique counter decorative objects",
        "rejection_reason": "Founder rejected antique counters and random table objects.",
        "tokens": "antique counter table objects decorative furniture",
    },
]

WATCH_SEEDS = [
    {
        "concept_id": "watch-glowing-eyes",
        "title": "Glowing human eyes",
        "family": "watch-repetition",
        "category": "cinematic-template",
        "visual_mechanism": "glowing-eyes",
        "environment": "human eye close-up",
        "rejection_reason": "January 6 used a galaxy eye. Do not make glowing eyes the daily morning template.",
        "tokens": "glowing eyes iris galaxy pupil mystical eye",
    },
    {
        "concept_id": "watch-galaxies",
        "title": "Galaxies as the default wonder",
        "family": "watch-repetition",
        "category": "cinematic-template",
        "visual_mechanism": "galaxy",
        "environment": "cosmic galaxy",
        "rejection_reason": "January 6 review: galaxies must not become a repetitive morning habit.",
        "tokens": "galaxy universe cosmic nebula stars iris",
    },
    {
        "concept_id": "watch-floating-tarot",
        "title": "Floating tarot cards",
        "family": "watch-repetition",
        "category": "cinematic-template",
        "visual_mechanism": "floating-tarot",
        "environment": "cosmic tarot field",
        "rejection_reason": "January 6 review: floating tarot cards must not become the daily template.",
        "tokens": "floating tarot cards dimensional cards cosmic tarot",
    },
    {
        "concept_id": "watch-gold-cosmic-type",
        "title": "Gold text on cosmic imagery",
        "family": "watch-repetition",
        "category": "cinematic-template",
        "visual_mechanism": "gold-cosmic-type",
        "environment": "cosmic background with centered gold type",
        "rejection_reason": "January 6 review: closing gold type on a cosmic plate felt like a flyer.",
        "tokens": "gold text cosmic background centered flyer type",
    },
]


def _connect(db_path: str) -> sqlite3.Connection:
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_memory(db_path: str = DEFAULT_DB) -> str:
    conn = _connect(db_path)
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS concepts (
            concept_id TEXT PRIMARY KEY,
            campaign_date TEXT,
            family TEXT,
            category TEXT,
            practitioner TEXT,
            service TEXT,
            subject TEXT,
            environment TEXT,
            visual_mechanism TEXT,
            transformation_type TEXT,
            opening_hook TEXT,
            payoff TEXT,
            camera TEXT,
            palette TEXT,
            humor TEXT,
            emotion TEXT,
            headline TEXT,
            supporting_copy TEXT,
            prompts TEXT,
            production_method TEXT,
            source_assets TEXT,
            approval_status TEXT,
            rejection_status TEXT,
            rejection_reason TEXT,
            revision_history TEXT,
            creative_score INTEGER,
            performance TEXT,
            title TEXT,
            tokens TEXT,
            updated_at TEXT
        );
        """
    )
    now = datetime.now(timezone.utc).isoformat()
    for seed, status in [(item, "rejected") for item in REJECTED_SEEDS] + [
        (item, "watch") for item in WATCH_SEEDS
    ]:
        conn.execute(
            """
            INSERT OR IGNORE INTO concepts (
                concept_id, family, category, environment, visual_mechanism,
                rejection_status, rejection_reason, title, tokens, approval_status, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'not_approved', ?)
            """,
            (
                seed["concept_id"],
                seed["family"],
                seed["category"],
                seed["environment"],
                seed["visual_mechanism"],
                status,
                seed["rejection_reason"],
                seed["title"],
                seed["tokens"],
                now,
            ),
        )
    conn.commit()
    conn.close()
    return db_path


def _tokens(text: str) -> List[str]:
    return [t for t in re.findall(r"[a-z0-9]+", (text or "").lower()) if len(t) > 2]


def similarity(a: str, b: str) -> float:
    sa, sb = set(_tokens(a)), set(_tokens(b))
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def remember(record: Dict[str, Any], db_path: str = DEFAULT_DB) -> None:
    init_memory(db_path)
    conn = _connect(db_path)
    fields = [
        "concept_id",
        "campaign_date",
        "family",
        "category",
        "practitioner",
        "service",
        "subject",
        "environment",
        "visual_mechanism",
        "transformation_type",
        "opening_hook",
        "payoff",
        "camera",
        "palette",
        "humor",
        "emotion",
        "headline",
        "supporting_copy",
        "prompts",
        "production_method",
        "source_assets",
        "approval_status",
        "rejection_status",
        "rejection_reason",
        "revision_history",
        "creative_score",
        "performance",
        "title",
        "tokens",
    ]
    payload = {k: record.get(k) for k in fields}
    payload["updated_at"] = datetime.now(timezone.utc).isoformat()
    for key in ("prompts", "source_assets", "revision_history", "performance"):
        if isinstance(payload.get(key), (dict, list)):
            payload[key] = json.dumps(payload[key])
    cols = ", ".join(payload.keys())
    placeholders = ", ".join("?" for _ in payload)
    updates = ", ".join(f"{k}=excluded.{k}" for k in payload if k != "concept_id")
    conn.execute(
        f"INSERT INTO concepts ({cols}) VALUES ({placeholders}) ON CONFLICT(concept_id) DO UPDATE SET {updates}",
        list(payload.values()),
    )
    conn.commit()
    conn.close()


def find_repetition(
    *,
    title: str,
    visual_mechanism: str,
    environment: str,
    tokens: str = "",
    db_path: str = DEFAULT_DB,
    threshold: float = 0.28,
) -> Dict[str, Any]:
    init_memory(db_path)
    conn = _connect(db_path)
    rows = conn.execute(
        "SELECT * FROM concepts WHERE rejection_status = 'rejected'"
    ).fetchall()
    watch_rows = conn.execute(
        "SELECT * FROM concepts WHERE rejection_status = 'watch'"
    ).fetchall()
    conn.close()
    query = " ".join([title, visual_mechanism, environment, tokens])

    def _collect(source_rows: Iterable[sqlite3.Row]) -> List[Dict[str, Any]]:
        found = []
        for row in source_rows:
            mechanism_hit = (visual_mechanism or "").strip().lower() == str(row["visual_mechanism"] or "").strip().lower()
            score = similarity(query, " ".join([
                str(row["title"] or ""),
                str(row["visual_mechanism"] or ""),
                str(row["environment"] or ""),
                str(row["tokens"] or ""),
            ]))
            if mechanism_hit or score >= threshold:
                found.append(
                    {
                        "concept_id": row["concept_id"],
                        "title": row["title"],
                        "visual_mechanism": row["visual_mechanism"],
                        "rejection_reason": row["rejection_reason"],
                        "similarity": round(score, 3),
                        "mechanism_match": mechanism_hit,
                    }
                )
        return found

    hits = _collect(rows)
    watch = _collect(watch_rows)
    return {
        "repetitive": bool(hits),
        "hits": hits,
        "watch": watch,
        "recycle_allowed": False if hits else True,
    }


def list_rejections(db_path: str = DEFAULT_DB) -> List[Dict[str, Any]]:
    init_memory(db_path)
    conn = _connect(db_path)
    rows = conn.execute(
        "SELECT concept_id, title, visual_mechanism, rejection_reason FROM concepts WHERE rejection_status='rejected'"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
