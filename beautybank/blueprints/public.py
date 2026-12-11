"""Blueprint halaman publik Beauty Bank (FR-02, FR-03, FR-05, FR-12, FR-13, FR-14, halaman statis)."""

from __future__ import annotations

from flask import Blueprint, abort, g, render_template, request

from beautybank.constants import (
    ARTICLE_STATUS_PUBLISHED,
    EDUCATION_TOPICS,
    LOCATION_STATUS_ACTIVE,
    PRODUCT_CATEGORIES,
    ROLE_PENYETOR,
    SUPPORTED_MATERIALS,
)
from beautybank.models import Article, BrandProfile, Location, Product
from beautybank.services.points import get_user_point_summary
from beautybank.services.transactions import compute_platform_impact

public_bp = Blueprint("public", __name__)


@public_bp.route("/")
def home():
    """Beranda publik (untuk Tamu) atau pengantar beranda dengan data dinamis dari database."""
    impact = compute_platform_impact("all")
    brands = BrandProfile.query.filter_by(is_active=True).order_by(BrandProfile.brand_name.asc()).limit(4).all()
    locations = Location.query.filter_by(status=LOCATION_STATUS_ACTIVE).order_by(Location.name.asc()).limit(3).all()
    articles = (
        Article.query.filter_by(status=ARTICLE_STATUS_PUBLISHED)
        .order_by(Article.published_at.desc(), Article.created_at.desc())
        .limit(3)
        .all()
    )

    point_summary = None
    if g.current_user and g.current_user.role == ROLE_PENYETOR:
        point_summary = get_user_point_summary(g.current_user.id)

    return render_template(
        "public/home.html",
        impact=impact,
        brands=brands,
        locations=locations,
        articles=articles,
        point_summary=point_summary,
    )


@public_bp.route("/produk")
def products():
    """Indeks Produk & status daur ulang dengan filter kategori + pencarian produsen/nama (FR-03)."""
    selected_category = request.args.get("kategori", "Semua").strip()
    search_query = request.args.get("q", "").strip()

    query = Product.query.filter_by(is_active=True)
    if selected_category and selected_category != "Semua" and selected_category in PRODUCT_CATEGORIES:
        query = query.filter_by(category=selected_category)
    if search_query:
        like_term = f"%{search_query}%"
        query = query.filter(
            (Product.name.ilike(like_term))
            | (Product.brand_name.ilike(like_term))
            | (Product.material.ilike(like_term))
        )

    items = query.order_by(Product.name.asc()).all()
    return render_template(
        "public/products.html",
        products=items,
        categories=("Semua",) + PRODUCT_CATEGORIES,
        selected_category=selected_category,
        search_query=search_query,
    )


@public_bp.route("/produk/<int:product_id>")
def product_detail(product_id: int):
    """Detail produk & panduan penyiapan kemasan."""
    product = Product.query.filter_by(id=product_id, is_active=True).first_or_404()
    return render_template("public/product_detail.html", product=product)


@public_bp.route("/lokasi")
def locations():
    """Peta dan daftar lokasi drop-box & pengepul aktif dengan filter material (FR-05, BR-17)."""
    selected_material = request.args.get("material", "Semua").strip()

    active_locations = (
        Location.query.filter_by(status=LOCATION_STATUS_ACTIVE)
        .order_by(Location.name.asc())
        .all()
    )

    if selected_material and selected_material != "Semua" and selected_material in SUPPORTED_MATERIALS:
        filtered = [loc for loc in active_locations if selected_material in loc.accepted_materials]
    else:
        selected_material = "Semua"
        filtered = active_locations

    locations_json = [loc.to_dict() for loc in filtered]
    return render_template(
        "public/locations.html",
        locations=filtered,
        locations_json=locations_json,
        materials=("Semua",) + SUPPORTED_MATERIALS,
        selected_material=selected_material,
    )


@public_bp.route("/edukasi")
def education():
    """Daftar artikel edukasi berstatus Published dengan filter topik (FR-12, BR-16)."""
    selected_topic = request.args.get("topik", "Semua").strip()
    query = Article.query.filter_by(status=ARTICLE_STATUS_PUBLISHED)
    if selected_topic and selected_topic != "Semua" and selected_topic in EDUCATION_TOPICS:
        query = query.filter_by(topic=selected_topic)
    else:
        selected_topic = "Semua"

    articles = query.order_by(Article.published_at.desc(), Article.created_at.desc()).all()
    return render_template(
        "public/education.html",
        articles=articles,
        topics=("Semua",) + EDUCATION_TOPICS,
        selected_topic=selected_topic,
    )


@public_bp.route("/edukasi/<int:article_id>")
def article_detail(article_id: int):
    """Baca detail artikel edukasi. Artikel Draft mengembalikan 404 untuk publik (BR-16)."""
    article = Article.query.filter_by(id=article_id, status=ARTICLE_STATUS_PUBLISHED).first()
    if article is None:
        abort(404)
    return render_template("public/article_detail.html", article=article)


@public_bp.route("/dampak")
def impact():
    """Halaman Dampak publik berdasarkan setoran terverifikasi (FR-13, BR-20)."""
    period = request.args.get("periode", "all").strip()
    if period not in ("all", "month", "3months", "year"):
        period = "all"
    stats = compute_platform_impact(period)
    return render_template("public/impact.html", impact=stats, selected_period=period)


@public_bp.route("/mitra")
def partners():
    """Daftar brand mitra aktif dan ringkasan program take-back (FR-14)."""
    brands = BrandProfile.query.filter_by(is_active=True).order_by(BrandProfile.brand_name.asc()).all()
    return render_template("public/partners.html", brands=brands)


@public_bp.route("/tentang")
def about():
    return render_template("public/static_page.html", page_key="tentang")


@public_bp.route("/kontak")
def contact():
    return render_template("public/static_page.html", page_key="kontak")


@public_bp.route("/faq")
def faq():
    return render_template("public/static_page.html", page_key="faq")


@public_bp.route("/syarat-ketentuan")
def terms():
    return render_template("public/static_page.html", page_key="syarat")


@public_bp.route("/kebijakan-privasi")
def privacy():
    return render_template("public/static_page.html", page_key="privasi")
