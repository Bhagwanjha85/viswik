import base64
import json
import os
import re
import threading
import time
import urllib.parse
import urllib.request
from django.contrib import messages
from django.db import OperationalError, ProgrammingError
from django.db.models import Avg, F, Q
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.safestring import mark_safe
from django.views.decorators.http import require_POST

from .chatbot_kb import get_chatbot_reply
from .forms import ContactInquiryForm, QuickHomeInquiryForm
from .services_catalog import SERVICES_BY_SLUG, SERVICES_CATALOG, match_service_slug
from .models import (
    AboutContent,
    BlogFeedback,
    BlogPost,
    CareerApplication,
    ContactInquiry,
    HomeSolutionShowcase,
    MediaAsset,
    OngoingProject,
    PortfolioProject,
    ProjectStage,
    ServiceItem,
    Testimonial,
)


def _is_rate_limited(request, key="inquiry_times", max_requests=5, window_seconds=60):
    """Simple session-based rate limiter to prevent form flooding."""
    now = time.time()
    timestamps = [t for t in request.session.get(key, []) if now - t < window_seconds]
    if len(timestamps) >= max_requests:
        request.session[key] = timestamps
        return True
    timestamps.append(now)
    request.session[key] = timestamps
    return False


DEFAULT_PORTFOLIO_ITEMS = [
    {
        "sequence_label": "01 / E-COMMERCE",
        "title": "B2B Wholesale Order Portal",
        "summary": "A clean web application allowing regional retailers to browse bulk catalogs, generate invoices, and track dispatches.",
        "client_type": "Distribution Business",
        "deliverables": "Web App + Inventory DB",
        "category": "software",
        "sector_tag": "E-commerce",
    },
    {
        "sequence_label": "02 / MANUFACTURING",
        "title": "Production Line Counter & Dashboard",
        "summary": "Infrared sensor unit mounted on an assembly belt sending real-time output counts to a factory supervisor dashboard.",
        "client_type": "Small Manufacturing Unit",
        "deliverables": "Sensor Unit + Live Web UI",
        "category": "both",
        "sector_tag": "Automation",
    },
    {
        "sequence_label": "03 / ROBOTICS",
        "title": "Guided Material-Carry Rover",
        "summary": "Four-wheel autonomous rover with obstacle detection and manual override built for an academic robotics exhibition.",
        "client_type": "Engineering Students",
        "deliverables": "Robot Chassis + Firmware",
        "category": "hardware",
        "sector_tag": "Robotics",
    },
    {
        "sequence_label": "04 / HEALTHCARE",
        "title": "Clinic Appointment & Record System",
        "summary": "Simple multi-user clinic software organizing daily doctor schedules, patient visits, and prescription printouts.",
        "client_type": "Healthcare Clinic",
        "deliverables": "Desktop/Web Software",
        "category": "software",
        "sector_tag": "Healthcare",
    },
    {
        "sequence_label": "05 / RESEARCH & TELECOM",
        "title": "Remote Environmental Telemetry Node",
        "summary": "Low-power sensor module logging temperature, humidity, and battery voltage over cellular link to a research archive.",
        "client_type": "Research Group",
        "deliverables": "Field Node + Data Portal",
        "category": "both",
        "sector_tag": "Research",
    },
    {
        "sequence_label": "06 / EDUCATION & GOV",
        "title": "Public Training & Certification Portal",
        "summary": "Structured informational website and student verification lookup built for a semi-government skill center.",
        "client_type": "Training Institute",
        "deliverables": "Website + Lookup Tool",
        "category": "software",
        "sector_tag": "Education",
    },
]

DEFAULT_ONGOING_PROJECTS = [
    {
        "code": "#PRJ-01",
        "title": "Campus Smart Attendance & RFID Reader",
        "summary": "Student card tap logs directly into web attendance sheet.",
        "field_category": "Education",
        "solution_type": "Software + Hardware",
        "current_stage": "Hardware Testing",
        "progress_percent": 80,
    },
    {
        "code": "#PRJ-02",
        "title": "Local Pharmacy Inventory & Expiry Alert App",
        "summary": "Tracks stock levels, batch dates, and daily billing.",
        "field_category": "Healthcare & Business",
        "solution_type": "Software / Web App",
        "current_stage": "UI & Database Build",
        "progress_percent": 65,
    },
    {
        "code": "#PRJ-03",
        "title": "Automated Greenhouse Irrigation Rig",
        "summary": "Soil moisture probes controlling water valves with phone alerts.",
        "field_category": "Automation & Research",
        "solution_type": "Software + Hardware",
        "current_stage": "Sensor Calibration",
        "progress_percent": 55,
    },
    {
        "code": "#PRJ-04",
        "title": "Consultant Portfolio & Booking Website",
        "summary": "Clean multi-page website with appointment request workflow.",
        "field_category": "Working Professional / IT",
        "solution_type": "Website",
        "current_stage": "Final Review",
        "progress_percent": 90,
    },
    {
        "code": "#PRJ-05",
        "title": "Shop-Floor Machine Runtime Logger",
        "summary": "Records machine uptime and sends shift summary reports.",
        "field_category": "Manufacturing",
        "solution_type": "Hardware + Dashboard",
        "current_stage": "Prototype Assembly",
        "progress_percent": 40,
    },
]


def home(request):
    if request.method == "POST":
        if _is_rate_limited(request):
            messages.error(request, "Too many requests in a short time. Please wait a minute and try again.")
            return redirect("home")
        quick_form = QuickHomeInquiryForm(request.POST)
        if quick_form.is_valid():
            try:
                inquiry = quick_form.save(commit=False)
                inquiry.client_type = "Business / Organization"
                inquiry.field_sector = "Business"
                inquiry.project_details = f"Quick callback request from Home page ({inquiry.solution_type})."
                inquiry.save()
                messages.success(
                    request,
                    f"Thank you, {inquiry.full_name}! We received your request and will contact you shortly.",
                )
            except (OperationalError, ProgrammingError):
                messages.warning(
                    request,
                    "Form validated, but database tables are not ready. Run migrate first.",
                )
            return redirect("home")
        messages.error(request, "Please fill in your name, valid email, and mobile number.")
    else:
        quick_form = QuickHomeInquiryForm()

    try:
        testimonials = list(Testimonial.objects.filter(is_active=True))
    except (OperationalError, ProgrammingError):
        testimonials = []

    try:
        blog_posts = list(BlogPost.objects.defer("image_data_uri")[:5])
    except (OperationalError, ProgrammingError):
        blog_posts = []

    return render(
        request,
        "core/home.html",
        {
            "active_page": "home",
            "quick_form": quick_form,
            "testimonials": testimonials,
            "blog_posts": blog_posts,
        },
    )


def about(request):
    try:
        about_content = AboutContent.objects.first()
    except (OperationalError, ProgrammingError):
        about_content = None
    return render(
        request,
        "core/about.html",
        {
            "active_page": "about",
            "about_content": about_content,
        },
    )


def _strip_legacy_pricing(text):
    if not text:
        return text
    s = text.replace(
        "Simple, fast, and responsive websites & software starting from INR 2,000 + hosting charges only.",
        "Simple, fast, and responsive websites & software tailored to your business goals.",
    )
    s = s.replace(
        "Starting at INR 2,000 + hosting made it easy",
        "Transparent upfront pricing and reliable support made it easy",
    )
    s = s.replace(
        "starting from INR 2,000 + hosting charges.",
        "tailored to your workflow.",
    )
    s = s.replace(
        "transparent cost starting INR 2,000 + hosting.",
        "transparent upfront cost estimate.",
    )
    s = re.sub(r"\s*[•·|-]?\s*from\s*(?:₹|rs\.?|inr)\s*2,?000(?:\s*\+\s*hosting(?:\s*charges?)?(?:\s*only)?)?", "", s, flags=re.IGNORECASE)
    s = re.sub(r"\s*starting\s*(?:from|at)\s*(?:₹|rs\.?|inr)\s*2,?000(?:\s*\+\s*hosting(?:\s*charges?)?(?:\s*only)?)?", "", s, flags=re.IGNORECASE)
    s = re.sub(r"\s*(?:₹|rs\.?|inr)\s*2,?000\b", "", s, flags=re.IGNORECASE)
    s = re.sub(r"\s*(?:₹|rs\.?|inr)\s*200\b", "", s, flags=re.IGNORECASE)
    return re.sub(r"\s{2,}", " ", s).strip()


def services(request):
    try:
        service_items = list(ServiceItem.objects.all())
        for svc in service_items:
            changed = False
            for field in ("badge_label", "description", "features", "tag_primary", "tag_secondary"):
                old = getattr(svc, field, "") or ""
                if "2,000" in old or "2000" in old or "₹200" in old or "INR 200" in old:
                    new = _strip_legacy_pricing(old)
                    if new != old:
                        setattr(svc, field, new)
                        changed = True
            if changed:
                svc.save(update_fields=["badge_label", "description", "features", "tag_primary", "tag_secondary"])
            svc.detail_slug = match_service_slug(svc.title)
    except (OperationalError, ProgrammingError):
        service_items = []
    try:
        project_stages = list(ProjectStage.objects.all())
    except (OperationalError, ProgrammingError):
        project_stages = []
    return render(
        request,
        "core/services.html",
        {
            "active_page": "services",
            "service_items": service_items,
            "project_stages": project_stages,
        },
    )


def service_detail(request, slug):
    service = SERVICES_BY_SLUG.get(slug)
    if not service:
        raise Http404("Service not found")
    other_services = [s for s in SERVICES_CATALOG if s["slug"] != slug][:3]
    return render(
        request,
        "core/service_detail.html",
        {
            "active_page": "services",
            "service": service,
            "other_services": other_services,
        },
    )


def industries(request):
    return redirect("/services/#industries")


def portfolio(request):
    selected_category = request.GET.get("category", "all").strip().lower()
    try:
        items = list(PortfolioProject.objects.all())
    except (OperationalError, ProgrammingError):
        items = []

    if not items:
        items = DEFAULT_PORTFOLIO_ITEMS

    return render(
        request,
        "core/portfolio.html",
        {
            "active_page": "portfolio",
            "portfolio_items": items,
            "selected_category": selected_category,
        },
    )


def projects(request):
    try:
        ongoing_items = list(OngoingProject.objects.all())
    except (OperationalError, ProgrammingError):
        ongoing_items = []

    if not ongoing_items:
        ongoing_items = DEFAULT_ONGOING_PROJECTS

    return render(
        request,
        "core/projects.html",
        {
            "active_page": "projects",
            "ongoing_items": ongoing_items,
        },
    )


def clients(request):
    try:
        testimonials = list(Testimonial.objects.filter(is_active=True))
    except (OperationalError, ProgrammingError):
        testimonials = []
    return render(
        request,
        "core/clients.html",
        {
            "active_page": "clients",
            "testimonials": testimonials,
        },
    )


def process(request):
    return redirect("/services/#process")


def contact(request):
    if request.method == "POST":
        if _is_rate_limited(request):
            messages.error(request, "Too many requests in a short time. Please wait a minute and try again.")
            return redirect("contact")
        form = ContactInquiryForm(request.POST)
        if form.is_valid():
            try:
                inquiry = form.save()
                messages.success(
                    request,
                    f"Inquiry saved: Thank you, {inquiry.full_name}. Your request for {inquiry.solution_type} ({inquiry.field_sector} — {inquiry.client_type}) has been recorded.",
                )
            except (OperationalError, ProgrammingError):
                messages.warning(
                    request,
                    "Form validated, but the database is not migrated yet. Please run 'python manage.py migrate' to store inquiries.",
                )
            return redirect("contact")
        messages.error(request, "Please correct the highlighted fields and try again.")
    else:
        form = ContactInquiryForm()

    return render(
        request,
        "core/contact.html",
        {
            "active_page": "contact",
            "form": form,
        },
    )


@require_POST
def chatbot_api(request):
    if _is_rate_limited(request, key="chat_times", max_requests=25, window_seconds=60):
        return JsonResponse({"reply": "Too many messages. Please wait a moment."}, status=429)
    try:
        payload = json.loads(request.body.decode("utf-8"))
        question = str(payload.get("question", ""))[:500]
    except (ValueError, UnicodeDecodeError):
        question = ""
    return JsonResponse({"reply": get_chatbot_reply(question)})


def _send_enquiry_email_async(name, email, mobile, requirement, message_text, referer_url):
    """Silently forward enquiry email server-side so no third-party page/logo is ever shown."""
    payload = urllib.parse.urlencode({
        "name": name,
        "email": email,
        "mobile": mobile,
        "requirement": requirement,
        "message": message_text or "(No additional message)",
        "_subject": f"New Project Enquiry from {name} — Viswik",
        "_template": "table",
        "_captcha": "false",
    }).encode("utf-8")

    headers = {
        "Accept": "application/json",
        "Content-Type": "application/x-www-form-urlencoded",
        "Referer": referer_url or "https://viswik.onrender.com/contact/",
        "Origin": referer_url.split("/contact")[0] if referer_url and "/contact" in referer_url else "https://viswik.onrender.com",
        "User-Agent": "Mozilla/5.0 (compatible; ViswikBot/1.0)",
    }

    try:
        req = urllib.request.Request(
            "https://formsubmit.co/ajax/viswiksoftware@gmail.com",
            data=payload,
            headers=headers,
            method="POST",
        )
        urllib.request.urlopen(req, timeout=8)
    except Exception:
        pass


def careers(request):
    if request.method == "POST":
        if _is_rate_limited(request, key="career_times", max_requests=6, window_seconds=60):
            messages.error(request, "Too many applications submitted recently. Please wait a minute.")
            return redirect("careers")

        full_name = (request.POST.get("full_name") or "").strip()[:120]
        email = (request.POST.get("email") or "").strip()[:180]
        phone = (request.POST.get("phone") or "").strip()[:40]
        position = (request.POST.get("position") or "Software Sales and Marketing Intern").strip()[:120]
        role_type = (request.POST.get("role_type") or "internship").strip().lower()
        if role_type not in ("internship", "full_time"):
            role_type = "internship"

        valid_durations = ("45 Days", "2 Months", "3 Months", "6 Months")
        if role_type == "internship":
            raw_duration = (request.POST.get("duration") or "2 Months").strip()[:30]
            duration = raw_duration if raw_duration in valid_durations else "2 Months"
            previous_experience = ""
        else:
            duration = ""
            previous_experience = (request.POST.get("previous_experience") or "").strip()[:240]

        college_or_city = (request.POST.get("college_or_city") or "").strip()[:160]
        cover_note = (request.POST.get("cover_note") or "").strip()[:1500]
        resume_file = request.FILES.get("resume_file")

        if not full_name or not email or not phone:
            messages.error(request, "Please fill in your Full Name, Email, and Mobile Number.")
            return redirect("careers")

        if not resume_file:
            messages.error(request, "Please upload your resume in PDF format (max 200 KB).")
            return redirect("careers")

        filename = os.path.basename(resume_file.name or "resume.pdf")[:255]
        if not filename.lower().endswith(".pdf"):
            messages.error(request, "Only PDF resume files (.pdf) are accepted.")
            return redirect("careers")

        if resume_file.size > 200 * 1024:
            messages.error(request, "Resume file must be 200 KB or smaller.")
            return redirect("careers")

        pdf_bytes = resume_file.read()
        if not pdf_bytes.startswith(b"%PDF"):
            messages.error(request, "Uploaded file is not a valid PDF document.")
            return redirect("careers")
        resume_file.seek(0)
        resume_b64 = base64.b64encode(pdf_bytes).decode("ascii")
        resume_data_uri = f"data:application/pdf;base64,{resume_b64}"

        CareerApplication.objects.create(
            full_name=full_name,
            email=email,
            phone=phone,
            position=position,
            role_type=role_type,
            duration=duration,
            previous_experience=previous_experience,
            college_or_city=college_or_city,
            resume_file=resume_file,
            resume_filename=filename,
            resume_data_uri=resume_data_uri,
            cover_note=cover_note,
        )
        suffix = f" ({duration})" if role_type == "internship" else " (Full-Time)"
        messages.success(
            request,
            f"Thank you, {full_name}! Your application for {position}{suffix} has been submitted successfully.",
        )
        return redirect("careers")

    return render(request, "core/careers.html", {"active_page": "careers"})


def terms(request):
    return render(request, "core/terms.html", {"active_page": "terms"})


def privacy(request):
    return render(request, "core/privacy.html", {"active_page": "privacy"})


def healthz(request):
    """Lightweight health check endpoint for Render (no DB query)."""
    return HttpResponse("ok", content_type="text/plain")


from html.parser import HTMLParser


_ALLOWED_BLOG_TAGS = {
    "p", "br", "b", "strong", "i", "em", "u", "s",
    "h2", "h3", "h4", "ul", "ol", "li", "blockquote", "a", "div", "span",
}
_VOID_BLOG_TAGS = {"br"}


class _BlogHTMLSanitizer(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.parts = []
        self.skip_depth = 0

    def handle_starttag(self, tag, attrs):
        t = tag.lower()
        if t in ("script", "style"):
            self.skip_depth += 1
            return
        if self.skip_depth or t not in _ALLOWED_BLOG_TAGS:
            return
        safe_attrs = []
        if t == "a":
            href = ""
            for k, v in attrs:
                if k.lower() == "href" and v:
                    vv = v.strip()
                    if vv.startswith(("http://", "https://", "mailto:", "/")):
                        href = vv
            if href:
                safe_attrs.append(f'href="{href}"')
                if href.startswith(("http://", "https://")):
                    safe_attrs.append('target="_blank"')
                    safe_attrs.append('rel="noopener noreferrer"')
        attr_str = (" " + " ".join(safe_attrs)) if safe_attrs else ""
        self.parts.append(f"<{t}{attr_str}>")

    def handle_endtag(self, tag):
        t = tag.lower()
        if t in ("script", "style"):
            self.skip_depth = max(0, self.skip_depth - 1)
            return
        if self.skip_depth or t not in _ALLOWED_BLOG_TAGS or t in _VOID_BLOG_TAGS:
            return
        self.parts.append(f"</{t}>")

    def handle_data(self, data):
        if self.skip_depth:
            return
        self.parts.append(data.replace("<", "&lt;").replace(">", "&gt;"))

    def handle_entityref(self, name):
        if not self.skip_depth:
            self.parts.append(f"&{name};")

    def handle_charref(self, name):
        if not self.skip_depth:
            self.parts.append(f"&#{name};")


def _render_blog_content(raw):
    text = (raw or "").strip()
    if not text:
        return ""
    if re.search(r"<(p|br|b|strong|i|em|u|h2|h3|h4|ul|ol|li|blockquote|a|div|span)\b", text, re.I):
        parser = _BlogHTMLSanitizer()
        parser.feed(text)
        parser.close()
        return mark_safe("".join(parser.parts))
    # Plain text fallback: convert paragraphs cleanly
    from django.utils.html import escape
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    return mark_safe("".join(f"<p>{escape(p).replace(chr(10), '<br>')}</p>" for p in paras))


def blog_list(request):
    q = (request.GET.get("q") or "").strip()
    category = (request.GET.get("category") or "").strip()
    tag = (request.GET.get("tag") or "").strip()
    sort = (request.GET.get("sort") or "newest").strip().lower()

    categories = []
    all_tags = []
    posts = []
    try:
        base_qs = BlogPost.objects.defer("image_data_uri")
        categories = sorted({c for c in base_qs.values_list("category", flat=True) if c})
        tag_set = set()
        for tstr in base_qs.values_list("tags", flat=True):
            for t in (tstr or "").split(","):
                tt = t.strip()
                if tt:
                    tag_set.add(tt)
        all_tags = sorted(tag_set, key=str.lower)

        qs = base_qs
        if q:
            qs = qs.filter(
                Q(title__icontains=q)
                | Q(excerpt__icontains=q)
                | Q(content__icontains=q)
                | Q(author__icontains=q)
                | Q(tags__icontains=q)
            )
        if category:
            qs = qs.filter(category__iexact=category)
        if tag:
            qs = qs.filter(tags__icontains=tag)

        if sort == "oldest":
            qs = qs.order_by("created_at", "id")
        elif sort == "popular":
            qs = qs.order_by("-likes_count", "-created_at", "-id")
        elif sort == "title":
            qs = qs.order_by("title", "-created_at")
        else:
            qs = qs.order_by("-is_featured", "-created_at", "-id")

        posts = list(qs)
    except (OperationalError, ProgrammingError):
        posts = []

    return render(
        request,
        "core/blog_list.html",
        {
            "active_page": "blog",
            "posts": posts,
            "q": q,
            "selected_category": category,
            "selected_tag": tag,
            "selected_sort": sort,
            "categories": categories,
            "all_tags": all_tags,
        },
    )


def blog_detail(request, slug):
    post = get_object_or_404(BlogPost, slug=slug)
    try:
        suggested = list(
            BlogPost.objects.exclude(pk=post.pk).defer("image_data_uri")[:6]
        )
    except (OperationalError, ProgrammingError):
        suggested = []
    try:
        feedbacks = list(post.feedbacks.all())
        agg = post.feedbacks.aggregate(avg=Avg("rating"))
        avg_rating = round(agg["avg"], 1) if agg["avg"] else None
    except (OperationalError, ProgrammingError):
        feedbacks = []
        avg_rating = None

    liked_ids = request.session.get("liked_blog_ids", [])
    return render(
        request,
        "core/blog_detail.html",
        {
            "active_page": "blog",
            "post": post,
            "rendered_content": _render_blog_content(post.content),
            "suggested_posts": suggested,
            "feedbacks": feedbacks,
            "feedback_count": len(feedbacks),
            "avg_rating": avg_rating,
            "liked_by_me": post.pk in liked_ids,
        },
    )


@require_POST
def blog_like(request, slug):
    post = get_object_or_404(BlogPost, slug=slug)
    liked_ids = list(request.session.get("liked_blog_ids", []))
    if post.pk in liked_ids:
        liked_ids.remove(post.pk)
        if post.likes_count > 0:
            BlogPost.objects.filter(pk=post.pk, likes_count__gt=0).update(likes_count=F("likes_count") - 1)
        liked = False
    else:
        liked_ids.append(post.pk)
        BlogPost.objects.filter(pk=post.pk).update(likes_count=F("likes_count") + 1)
        liked = True
    request.session["liked_blog_ids"] = liked_ids
    post.refresh_from_db(fields=["likes_count"])
    return JsonResponse({"ok": True, "liked": liked, "likes_count": post.likes_count})


@require_POST
def blog_feedback(request, slug):
    post = get_object_or_404(BlogPost, slug=slug)
    name = (request.POST.get("name") or "").strip()[:120]
    email = (request.POST.get("email") or "").strip()[:180]
    comment = (request.POST.get("comment") or "").strip()[:1500]
    try:
        rating = int(request.POST.get("rating") or 5)
    except ValueError:
        rating = 5
    rating = max(1, min(5, rating))

    if not name or not comment:
        messages.error(request, "Please enter your name and feedback message.")
        return redirect(f"/blog/{post.slug}/#blog-feedback")

    BlogFeedback.objects.create(
        post=post,
        name=name,
        email=email,
        rating=rating,
        comment=comment,
    )
    messages.success(request, "Thank you! Your feedback has been submitted.")
    return redirect(f"/blog/{post.slug}/#blog-feedback")


def blog_image_view(request, pk):
    post = get_object_or_404(BlogPost, pk=pk)
    if post.image_data_uri and "," in post.image_data_uri:
        header, b64_part = post.image_data_uri.split(",", 1)
        mime = header[5:].split(";", 1)[0] or "image/jpeg"
        try:
            raw = base64.b64decode(b64_part)
        except Exception:
            raise Http404("Invalid blog image.")
        resp = HttpResponse(raw, content_type=mime)
        resp["Cache-Control"] = "public, max-age=604800, immutable"
        return resp
    if post.image_file:
        try:
            with post.image_file.open("rb") as f:
                data = f.read()
        except Exception:
            raise Http404("Blog image not found.")
        resp = HttpResponse(data, content_type="image/jpeg")
        resp["Cache-Control"] = "public, max-age=604800, immutable"
        return resp
    if post.image_url:
        return redirect(post.image_url)
    raise Http404("Blog image not found.")


def media_asset_view(request, pk):
    """Serve a single MediaAsset with long browser caching so pages never embed huge base64 blobs."""
    asset = get_object_or_404(MediaAsset, pk=pk)
    ext = (asset.external_url or "").strip()
    if ext.startswith("data:") and "," in ext:
        header, b64_part = ext.split(",", 1)
        mime = header[5:].split(";", 1)[0] or "image/png"
        try:
            raw = base64.b64decode(b64_part)
        except Exception:
            raise Http404("Invalid media data.")
        resp = HttpResponse(raw, content_type=mime)
        resp["Cache-Control"] = "public, max-age=604800, immutable"
        return resp
    if ext.startswith(("http://", "https://", "/")):
        return redirect(ext)
    if asset.file:
        try:
            with asset.file.open("rb") as f:
                data = f.read()
        except Exception:
            raise Http404("Media file not found.")
        ctype = "video/mp4" if asset.media_type == "video" else "application/octet-stream"
        resp = HttpResponse(data, content_type=ctype)
        resp["Cache-Control"] = "public, max-age=604800, immutable"
        return resp
    raise Http404("Media not found.")


def refund_policy(request):
    return redirect("privacy")


@require_POST
def enquiry_api(request):
    """Save enquiry to Django / Neon DB and silently notify viswiksoftware@gmail.com."""
    if _is_rate_limited(request, key="enquiry_api_times", max_requests=10, window_seconds=60):
        return JsonResponse({"ok": False, "error": "Too many requests. Please wait a moment."}, status=429)

    name = (request.POST.get("name") or "").strip()[:120]
    email = (request.POST.get("email") or "").strip()[:180]
    mobile = (request.POST.get("mobile") or "").strip()[:40]
    requirement = (request.POST.get("requirement") or "").strip()[:80]
    message_text = (request.POST.get("message") or "").strip()[:2000]

    if not name or not email or not mobile or not requirement:
        return JsonResponse({"ok": False, "error": "Please fill in Name, Email, Mobile Number, and Requirements."}, status=400)

    db_saved = False
    try:
        ContactInquiry.objects.create(
            full_name=name,
            email=email,
            phone=mobile,
            client_type="Business / Organization",
            solution_type=requirement,
            field_sector="Other",
            project_details=message_text or "(No additional message)",
        )
        db_saved = True
    except (OperationalError, ProgrammingError):
        pass

    referer = request.META.get("HTTP_REFERER") or "https://viswik.onrender.com/contact/"
    threading.Thread(
        target=_send_enquiry_email_async,
        args=(name, email, mobile, requirement, message_text, referer),
        daemon=True,
    ).start()

    if db_saved:
        return JsonResponse({"ok": True})
    return JsonResponse({"ok": True, "note": "forwarded"})
