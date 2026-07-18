#!/usr/bin/env python3
"""Auditable metadata harvester for the glossy-surface GS research map.

Only public, structured APIs are queried (OpenAlex, Crossref and arXiv).
The output is a candidate inventory; it does not claim full-text access.
"""

from __future__ import annotations

import csv
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "literature"
OPENALEX = "https://api.openalex.org/works"
CROSSREF = "https://api.crossref.org/works/"
ARXIV = "https://export.arxiv.org/api/query"
CONTACT = "nature-skills@users.noreply.github.com"
USER_AGENT = f"GlossySurfaceResearchMap/0.1 (mailto:{CONTACT})"

CLUSTERS = {
    "C01_3DGS_foundations": "3D Gaussian splatting radiance field novel view synthesis",
    "C02_surface_aligned_GS": "2D Gaussian splatting surface aligned gaussian reconstruction",
    "C03_GS_mesh_extraction": "Gaussian splatting mesh extraction surface reconstruction",
    "C04_GS_SDF_hybrids": "Gaussian splatting signed distance field hybrid surface reconstruction",
    "C05_sparse_generalizable_GS": "generalizable sparse view Gaussian splatting surface reconstruction",
    "C06_GS_geometry_regularization": "Gaussian splatting geometry normal depth regularization surface",
    "C07_GS_inverse_rendering": "Gaussian splatting inverse rendering material illumination",
    "C08_GS_relighting_BRDF": "Gaussian splatting relighting BRDF material decomposition",
    "C09_GS_raytracing_interreflection": "Gaussian splatting ray tracing interreflection indirect illumination",
    "C10_reflective_GS": "Gaussian splatting glossy specular reflective surface reconstruction",
    "C11_nonLambertian_NeRF": "NeRF non-Lambertian glossy specular reflection view dependent",
    "C12_NeRF_inverse_rendering": "neural radiance field inverse rendering material lighting relighting",
    "C13_NeRF_SDF_surface": "neural implicit signed distance field surface reconstruction multi view",
    "C14_reflective_refractive_geometry": "multi view reflective transparent refractive surface reconstruction",
    "C15_specular_separation_normals": "multi view specular separation surface normal estimation photometric stereo",
    "C16_PBR_datasets": "inverse rendering dataset PBR material illumination geometry ground truth",
    "C17_mesh_texture_baking": "mesh texture UV atlas PBR material baking neural rendering",
}

# Title seeds prevent broad semantic search from crowding out direct competitors.
# Misspelled/non-existent seeds simply fail the similarity gate and are audited.
SEEDS = {
    "C01_3DGS_foundations": [
        "3D Gaussian Splatting for Real-Time Radiance Field Rendering",
        "Mip-Splatting: Alias-free 3D Gaussian Splatting",
        "Scaffold-GS: Structured 3D Gaussians for View-Adaptive Rendering",
    ],
    "C02_surface_aligned_GS": [
        "2D Gaussian Splatting for Geometrically Accurate Radiance Fields",
        "Gaussian Surfels: High Quality Radiance Splatting for Surface Reconstruction",
        "Manifold Gaussian Splatting for Neural Rendering",
    ],
    "C03_GS_mesh_extraction": [
        "SuGaR: Surface-Aligned Gaussian Splatting for Efficient 3D Mesh Reconstruction and High-Quality Mesh Rendering",
        "Gaussian Opacity Fields: Efficient Adaptive Surface Reconstruction in Unbounded Scenes",
        "GS2Mesh: Surface Reconstruction from Gaussian Splatting via Novel Stereo Views",
        "DN-Splatter: Depth and Normal Priors for Gaussian Splatting and Meshing",
        "MILo: Mesh-In-the-Loop Gaussian Splatting for Detailed and Efficient Surface Reconstruction",
        "Quadratic Gaussian Splatting: High Quality Surface Reconstruction with Second-order Geometric Primitives",
    ],
    "C04_GS_SDF_hybrids": [
        "NeuSG: Neural Implicit Surface Reconstruction with 3D Gaussian Splatting Guidance",
        "GSDF: 3DGS Meets SDF for Improved Rendering and Reconstruction",
        "Implicit Surface Reconstruction with 3D Gaussian Splatting",
        "SurfaceSplat: Connecting Surface Reconstruction and Gaussian Splatting",
    ],
    "C05_sparse_generalizable_GS": [
        "pixelSplat: 3D Gaussian Splats from Image Pairs for Scalable Generalizable 3D Reconstruction",
        "InstantSplat: Sparse-view Gaussian Splatting in Seconds",
        "CoR-GS: Sparse-View 3D Gaussian Splatting via Co-regularization",
        "GSRecon: Efficient Generalizable Gaussian Splatting for Surface Reconstruction from Sparse Views",
    ],
    "C06_GS_geometry_regularization": [
        "RaDe-GS: Rasterizing Depth in Gaussian Splatting",
        "PGSR: Planar-based Gaussian Splatting for Efficient and High-Fidelity Surface Reconstruction",
        "MGSR: 2D/3D Mutual-boosted Gaussian Splatting for High-fidelity Surface Reconstruction under Various Light Conditions",
        "Texture-GS: Disentangling the Geometry and Texture for 3D Gaussian Splatting Editing",
    ],
    "C07_GS_inverse_rendering": [
        "GS-IR: 3D Gaussian Splatting for Inverse Rendering",
        "GaussianShader: 3D Gaussian Splatting with Shading Functions for Reflective Surfaces",
        "Relightable 3D Gaussians: Realistic Point Cloud Relighting with BRDF Decomposition and Ray Tracing",
        "IR-HGP: Physically-Aware Gaussian Inverse Rendering for High-Illumination Scenes via Generative Priors",
    ],
    "C08_GS_relighting_BRDF": [
        "Spec-Gaussian: Anisotropic View-Dependent Appearance for 3D Gaussian Splatting",
        "BiGS: Bidirectional Gaussian Primitives for Relightable 3D Gaussian Splatting",
        "SVG-IR: Spatially-Varying Gaussian Splatting for Inverse Rendering",
        "PRTGS: Precomputed Radiance Transfer of Gaussian Splats for Real-Time High-Quality Relighting",
        "RTR-GS: 3D Gaussian Splatting for Inverse Rendering with Radiance Transfer and Reflection",
    ],
    "C09_GS_raytracing_interreflection": [
        "IRGS: Inter-Reflective Gaussian Splatting with 2D Gaussian Ray Tracing",
        "3D Gaussian Ray Tracing: Fast Tracing of Particle Scenes",
    ],
    "C10_reflective_GS": [
        "SSR-GS: Separating Specular Reflection in Gaussian Splatting for Glossy Surface Reconstruction",
        "GS-ROR2: Bidirectional-guided 3DGS and SDF for Reflective Object Relighting and Reconstruction",
    ],
    "C11_nonLambertian_NeRF": [
        "Ref-NeRF: Structured View-Dependent Appearance for Neural Radiance Fields",
        "NeRFReN: Neural Radiance Fields with Reflections",
        "NeRF-Casting: Improved View-Dependent Appearance with Consistent Reflections",
        "ENVIDR: Implicit Differentiable Renderer with Neural Environment Lighting",
        "Mirror-NeRF: Learning Neural Radiance Fields for Mirrors with Whitted-Style Ray Tracing",
        "TraM-NeRF: Tracing Mirror and Near-Perfect Specular Reflections through Neural Radiance Fields",
    ],
    "C12_NeRF_inverse_rendering": [
        "NeRFactor: Neural Factorization of Shape and Reflectance Under an Unknown Illumination",
        "PhySG: Inverse Rendering with Spherical Gaussians for Physics-based Material Editing and Relighting",
        "NeRV: Neural Reflectance and Visibility Fields for Relighting and View Synthesis",
        "NeILF: Neural Incident Light Field for Physically-based Material Estimation",
        "NeILF++: Inter-Reflectable Light Fields for Geometry and Material Estimation",
        "TensoIR: Tensorial Inverse Rendering",
        "InvRender: 3D Scene Reconstruction with Single-Stage Inverse Rendering",
        "SAMURAI: Shape And Material from Unconstrained Real-world Arbitrary Image collections",
    ],
    "C13_NeRF_SDF_surface": [
        "IDR: Multiview Neural Surface Reconstruction by Disentangling Geometry and Appearance",
        "NeuS: Learning Neural Implicit Surfaces by Volume Rendering for Multi-view Reconstruction",
        "Volume Rendering of Neural Implicit Surfaces",
        "UNISURF: Unifying Neural Implicit Surfaces and Radiance Fields for Multi-View Reconstruction",
        "MonoSDF: Exploring Monocular Geometric Cues for Neural Implicit Surface Reconstruction",
        "Neuralangelo: High-Fidelity Neural Surface Reconstruction",
        "NeuralWarp: Time-Conditioned Warping for Neural Surface Reconstruction in the Wild",
        "Geo-NeuS: Geometry-Consistent Neural Implicit Surfaces Learning for Multi-view Reconstruction",
        "RegSDF: Refined Neural Implicit Surface Reconstruction with Regularized Sphere Tracing",
    ],
    "C14_reflective_refractive_geometry": [
        "NeRO: Neural Geometry and BRDF Reconstruction of Reflective Objects from Multiview Images",
        "Ref-NeuS: Ambiguity-Reduced Neural Implicit Surface Learning for Multi-View Reconstruction with Reflection",
        "Factored-NeuS: Reconstructing Surfaces, Illumination, and Materials of Possibly Glossy Objects",
        "NeRRF: 3D Reconstruction and View Synthesis for Transparent and Specular Objects",
        "Reconstructing Scenes with Mirror and Glass Surfaces",
    ],
    "C15_specular_separation_normals": [
        "DiLiGenT-MV: A Multi-View Photometric Stereo Benchmark Dataset",
        "Combining Photogrammetry and Photometric Stereo to Achieve Precise and Complete 3D Reconstruction",
        "Deflectometry for Specular Surfaces: An Overview",
    ],
    "C16_PBR_datasets": [
        "The Stanford-ORB Dataset: A Real-World 3D Object Inverse Rendering Benchmark",
        "OpenIllumination: A Multi-Illumination Dataset for Inverse Rendering Evaluation on Real Objects",
        "ReLight My NeRF: A Dataset for Novel View Synthesis and Relighting of Real World Objects",
        "DTU Robot Image Data Sets for Evaluation of Robotic Reconstruction Systems",
        "Tanks and Temples: Benchmarking Large-Scale Scene Reconstruction",
        "BlendedMVS: A Large-Scale Dataset for Generalized Multi-View Stereo Networks",
        "Mip-NeRF 360: Unbounded Anti-Aliased Neural Radiance Fields",
        "MobileBrick: Building LEGO for 3D Reconstruction on Mobile Devices",
    ],
    "C17_mesh_texture_baking": [
        "NeuTex: Neural Texture Mapping for Volumetric Neural Rendering",
        "Texture Fields: Learning Texture Representations in Function Space",
        "NeuMesh: Learning Disentangled Neural Mesh-based Implicit Field for Geometry and Texture Editing",
        "Nerf2Mesh: A Hybrid NeRF-Mesh Representation for Accurate 3D Modeling",
        "Extracting Triangular 3D Models, Materials, and Lighting From Images",
    ],
}

FIELDS = [
    "id", "title", "authors", "year", "venue", "status", "doi", "arxiv_id",
    "primary_url", "metadata_url", "access_level", "verified_sources",
    "full_text_path", "read_sections", "relevance", "tags", "notes",
]


def get_json(url: str, timeout: int = 30, retries: int = 3) -> dict:
    req = urllib.request.Request(
        url,
        headers={"Accept": "application/json", "User-Agent": USER_AGENT},
    )
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code != 429 or attempt + 1 >= retries:
                raise
            retry_after = int(exc.headers.get("Retry-After", "2"))
            time.sleep(max(retry_after, 2 ** attempt))
    raise RuntimeError("unreachable retry state")


def normalize_title(title: str) -> str:
    text = unicodedata.normalize("NFKD", title).casefold()
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def title_tokens(title: str) -> set[str]:
    stop = {"a", "an", "the", "of", "for", "with", "and", "in", "on", "to", "via"}
    return {t for t in normalize_title(title).split() if t not in stop}


def title_similarity(a: str, b: str) -> float:
    ta, tb = title_tokens(a), title_tokens(b)
    return len(ta & tb) / max(1, len(ta | tb))


def extract_arxiv_id(work: dict) -> str:
    doi = (work.get("doi") or "").lower()
    marker = "10.48550/arxiv."
    if marker in doi:
        return doi.split(marker, 1)[1]
    for loc in work.get("locations") or []:
        for value in (loc.get("landing_page_url"), loc.get("pdf_url")):
            match = re.search(r"arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5})(?:v\d+)?", value or "")
            if match:
                return match.group(1)
    return ""


def venue_of(work: dict) -> str:
    primary = work.get("primary_location") or {}
    source = primary.get("source") or {}
    return source.get("display_name") or work.get("type_crossref") or work.get("type") or ""


def primary_url_of(work: dict) -> str:
    primary = work.get("primary_location") or {}
    return primary.get("landing_page_url") or primary.get("pdf_url") or work.get("doi") or work.get("id") or ""


def openalex_search(cluster: str, query: str, per_page: int = 16) -> list[dict]:
    params = {
        "search": query,
        "per-page": per_page,
        "mailto": CONTACT,
        "select": "id,doi,title,publication_year,authorships,primary_location,locations,type,type_crossref,relevance_score,open_access",
    }
    url = OPENALEX + "?" + urllib.parse.urlencode(params)
    data = get_json(url)
    rows = []
    for work in data.get("results", []):
        title = work.get("title") or ""
        if not title:
            continue
        doi = (work.get("doi") or "").removeprefix("https://doi.org/").lower()
        authors = [
            (a.get("author") or {}).get("display_name") or ""
            for a in work.get("authorships") or []
        ]
        oa = work.get("open_access") or {}
        rows.append({
            "title": title,
            "authors": authors,
            "year": work.get("publication_year") or "",
            "venue": venue_of(work),
            "doi": doi,
            "arxiv_id": extract_arxiv_id(work),
            "primary_url": primary_url_of(work),
            "openalex_url": work.get("id") or "",
            "access_level": "open" if oa.get("is_oa") else "metadata",
            "clusters": {cluster},
            "query_score": float(work.get("relevance_score") or 0.0),
        })
    return rows


def openalex_seed(cluster: str, title: str) -> tuple[dict | None, dict]:
    rows = openalex_search(cluster, title, per_page=3)
    best = max(rows, key=lambda r: title_similarity(title, r["title"]), default=None)
    sim = title_similarity(title, best["title"]) if best else 0.0
    audit = {"cluster": cluster, "seed": title, "best_title": best["title"] if best else "", "similarity": round(sim, 3)}
    return (best if sim >= 0.72 else None), audit


def merge_candidates(candidates: list[dict]) -> list[dict]:
    merged: list[dict] = []
    doi_index: dict[str, int] = {}
    title_index: dict[str, int] = {}
    for row in candidates:
        doi = row["doi"]
        norm = normalize_title(row["title"])
        idx = doi_index.get(doi) if doi else None
        if idx is None:
            idx = title_index.get(norm)
        if idx is None:
            idx = len(merged)
            merged.append(row)
            if doi:
                doi_index[doi] = idx
            title_index[norm] = idx
        else:
            merged[idx]["clusters"].update(row["clusters"])
            merged[idx]["query_score"] = max(merged[idx]["query_score"], row["query_score"])
            if not merged[idx]["arxiv_id"]:
                merged[idx]["arxiv_id"] = row["arxiv_id"]
            if merged[idx]["access_level"] == "metadata" and row["access_level"] == "open":
                merged[idx]["access_level"] = "open"
                merged[idx]["primary_url"] = row["primary_url"]
            if row.get("seed_match"):
                merged[idx]["seed_match"] = True
    return merged


def verify_crossref(row: dict) -> dict:
    doi = row.get("doi") or ""
    if not doi:
        return {"ok": False, "source": "", "url": "", "note": "no DOI"}
    url = CROSSREF + urllib.parse.quote(doi, safe="") + "?mailto=" + urllib.parse.quote(CONTACT)
    try:
        item = get_json(url)["message"]
    except Exception as exc:  # per-record failure is recorded, not fatal
        return {"ok": False, "source": "Crossref", "url": url, "note": f"Crossref failure: {exc}"}
    cr_title = " ".join(item.get("title") or [])
    sim = title_similarity(row["title"], cr_title)
    year = ""
    for field in ("published-print", "published-online", "issued", "created"):
        parts = (item.get(field) or {}).get("date-parts") or []
        if parts and parts[0]:
            year = parts[0][0]
            break
    ok = sim >= 0.90 and (not year or not row["year"] or abs(int(year) - int(row["year"])) <= 1)
    return {
        "ok": ok,
        "source": "Crossref",
        "url": "https://api.crossref.org/works/" + urllib.parse.quote(doi, safe=""),
        "note": f"title_jaccard={sim:.3f}; crossref_year={year}",
        "title": cr_title,
        "year": year,
    }


def verify_arxiv(row: dict) -> dict:
    arxiv_id = row.get("arxiv_id") or ""
    if not arxiv_id:
        return {"ok": False, "source": "", "url": "", "note": "no arXiv ID"}
    params = urllib.parse.urlencode({"id_list": arxiv_id, "max_results": 1})
    url = ARXIV + "?" + params
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            xml = response.read().decode("utf-8", errors="replace")
    except Exception as exc:
        return {"ok": False, "source": "arXiv", "url": url, "note": f"arXiv failure: {exc}"}
    title_match = re.search(r"<entry>.*?<title>(.*?)</title>", xml, flags=re.S)
    ax_title = re.sub(r"\s+", " ", title_match.group(1)).strip() if title_match else ""
    sim = title_similarity(row["title"], ax_title)
    return {
        "ok": sim >= 0.90,
        "source": "arXiv",
        "url": "https://export.arxiv.org/api/query?id_list=" + arxiv_id,
        "note": f"title_jaccard={sim:.3f}",
        "title": ax_title,
    }


def verification(row: dict) -> dict:
    result = verify_crossref(row)
    if result["ok"]:
        return result
    ax = verify_arxiv(row)
    return ax if ax["ok"] else result


def relevance(row: dict) -> str:
    clusters = row["clusters"]
    direct = {
        "C02_surface_aligned_GS", "C03_GS_mesh_extraction", "C04_GS_SDF_hybrids",
        "C07_GS_inverse_rendering", "C08_GS_relighting_BRDF",
        "C09_GS_raytracing_interreflection", "C10_reflective_GS",
    }
    return "high" if clusters & direct else "medium"


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    all_rows: list[dict] = []
    failures: list[str] = []
    search_audit: list[dict] = []
    for cluster, query in CLUSTERS.items():
        started = time.time()
        try:
            rows = openalex_search(cluster, query)
            all_rows.extend(rows)
            search_audit.append({
                "cluster": cluster, "query": query, "source": "OpenAlex",
                "count": len(rows), "elapsed_s": round(time.time() - started, 3), "status": "ok",
            })
        except Exception as exc:
            failures.append(f"{cluster}: {exc}")
            search_audit.append({
                "cluster": cluster, "query": query, "source": "OpenAlex", "count": 0,
                "elapsed_s": round(time.time() - started, 3), "status": f"failed: {exc}",
            })

    seed_audit = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        future_map = {
            pool.submit(openalex_seed, cluster, title): (cluster, title)
            for cluster, titles in SEEDS.items() for title in titles
        }
        for future in as_completed(future_map):
            cluster, title = future_map[future]
            try:
                row, audit = future.result()
                seed_audit.append(audit)
                if row:
                    row["clusters"].add(cluster)
                    row["seed_match"] = True
                    all_rows.append(row)
            except Exception as exc:
                seed_audit.append({"cluster": cluster, "seed": title, "best_title": "", "similarity": 0.0, "error": str(exc)})

    rows = merge_candidates(all_rows)
    # Prefer multi-cluster relevance, then OpenAlex query score and recency.
    rows.sort(
        key=lambda r: (bool(r.get("seed_match")), len(r["clusters"]), r["query_score"], int(r["year"] or 0)),
        reverse=True,
    )
    # Keep a broad auditable pool while bounding API load.
    rows = rows[:100]

    verified: dict[int, dict] = {}
    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = {pool.submit(verification, row): i for i, row in enumerate(rows)}
        for future in as_completed(futures):
            i = futures[future]
            try:
                verified[i] = future.result()
            except Exception as exc:
                verified[i] = {"ok": False, "source": "", "url": "", "note": f"verification exception: {exc}"}

    inventory = []
    raw = []
    for i, row in enumerate(rows, start=1):
        v = verified.get(i - 1, {"ok": False, "source": "", "url": "", "note": "missing result"})
        sources = ["OpenAlex"] + ([v["source"]] if v.get("ok") and v.get("source") else [])
        status = "verified" if len(sources) >= 2 else "single_source"
        tags = sorted(row["clusters"])
        item = {
            "id": f"P{i:03d}",
            "title": row["title"],
            "authors": "; ".join(a for a in row["authors"] if a),
            "year": row["year"],
            "venue": row["venue"],
            "status": status,
            "doi": row["doi"],
            "arxiv_id": row["arxiv_id"],
            "primary_url": row["primary_url"],
            "metadata_url": v.get("url") or row["openalex_url"],
            "access_level": "metadata",
            "verified_sources": ";".join(sources),
            "full_text_path": "",
            "read_sections": "",
            "relevance": relevance(row),
            "tags": ";".join(tags),
            "notes": v.get("note") or "",
        }
        inventory.append(item)
        raw.append({"inventory": item, "openalex": row | {"clusters": tags}, "verification": v})

    with (OUT_DIR / "paper_inventory.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(inventory)
    with (OUT_DIR / "raw_candidate_audit.json").open("w", encoding="utf-8") as handle:
        json.dump({"searches": search_audit, "seed_audit": seed_audit, "failures": failures, "records": raw}, handle, ensure_ascii=False, indent=2)

    verified_count = sum(1 for row in inventory if row["status"] == "verified")
    print(json.dumps({
        "queries": len(CLUSTERS), "retrieved_before_dedup": len(all_rows),
        "deduplicated_pool": len(merge_candidates(all_rows)), "inventory": len(inventory),
        "two_source_verified": verified_count, "failures": failures,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
