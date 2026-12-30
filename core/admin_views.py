import base64
import os
from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import (
    AboutContent,
    BlogPost,
    CareerApplication,
    ContactInquiry,
    HomeSolutionShowcase,
    MediaAsset,
    PortfolioProject,
    ProjectStage,
    ServiceItem,
    Testimonial,
)


def _has_new_media(request):
    if request.FILES.getlist("media_files"):
        return True
    return any(line.strip() for line in (request.POST.get("media_urls") or "").splitlines())


def _save_multiple_media(request, section, object_id, replace=False):
    if replace and _has_new_media(request):
        MediaAsset.objects.filter(section=section, object_id=object_id).delete()

    for f in request.FILES.getlist("media_files"):
        ctype = (getattr(f, "content_type", "") or "").lower()
        mtype = "video" if ctype.startswith("video/") or f.name.lower().endswith((".mp4", ".webm", ".mov")) else "image"
        data_uri = ""
        if mtype == "image" and f.size <= 5 * 1024 * 1024:
            mime = ctype if ctype.startswith("image/") else "image/png"
            encoded = base64.b64encode(f.read()).decode("ascii")
            data_uri = f"data:{mime};base64,{encoded}"
            f.seek(0)
        MediaAsset.objects.create(section=section, object_id=object_id, media_type=mtype, file=f, external_url=data_uri)

    for raw_url in (request.POST.get("media_urls") or "").splitlines():
        url = raw_url.strip()
        if url:
            mtype = "video" if url.lower().endswith((".mp4", ".webm", ".mov")) else "image"
            MediaAsset.objects.create(section=section, object_id=object_id, media_type=mtype, external_url=url)
from .views import DEFAULT_PORTFOLIO_ITEMS


def _seed_defaults_if_empty():
    """Populate default website data into DB once so Admin shows all existing content."""
    if not PortfolioProject.objects.exists():
        for idx, item in enumerate(DEFAULT_PORTFOLIO_ITEMS, start=1):
            PortfolioProject.objects.create(display_order=idx, **item)

    if not Testimonial.objects.exists():
        defaults = [
            ("Aarav Kumar", "Engineering Student", "AK", "Viswik delivered our student portal and dashboard on time with clean, easy-to-follow documentation."),
            ("Rohit Sharma", "Business Owner", "RS", "Our wholesale e-commerce website and stock tracker run smoothly every day. Great support!"),
            ("Dr. Priya Mehta", "Clinic Director", "PM", "Viswik built our clinic appointment software cleanly and quickly. Our staff learned it on day one."),
            ("Neha Verma", "R&D Consultant", "NV", "Excellent patent-ready PoC documentation and reliable maintenance support whenever we need updates."),
            ("Vikram Gupta", "Startup Founder", "VG", "Transparent upfront pricing and reliable support made it easy for our startup to launch fast with zero hidden costs."),
        ]
        for idx, (name, occ, init, quote) in enumerate(defaults, start=1):
            Testimonial.objects.create(name=name, occupation=occ, initials=init, quote=quote, display_order=idx)

    if not HomeSolutionShowcase.objects.exists():
        HomeSolutionShowcase.objects.create(
            title="Websites, Applications & Custom Software",
            description="Clean, scalable digital products tailored to your workflow.",
            highlight_points="Websites & Portals: Business, educational, and personal websites\nWeb & Mobile Apps: Management dashboards, e-commerce, and ordering\nBackend & Automation: Databases, APIs, and workflow scripts",
            image_url="/static/images/project-web.svg",
            display_order=1,
        )

    if not ServiceItem.objects.exists():
        services = [
            ("SERVICE 01", "Website Development", "Simple, fast, and responsive websites & software tailored to your business goals.", "Company & organization websites\nPersonal portfolios & resumes\nEducational & event portals", "Websites", "Responsive"),
            ("SERVICE 02", "Custom Software & Web Apps", "Tailored software systems designed to manage data, users, billing, inventory, and operations.", "Desktop & browser-based tools\nAdmin dashboards & reporting\nDatabase design & APIs", "Web Apps", "Databases"),
            ("SERVICE 03", "Mobile & Client Applications", "Practical applications built for customers, field staff, students, and internal teams.", "Android & cross-platform apps\nBooking, tracking & service apps\nOffline-friendly field utilities", "Mobile Apps", "Utilities"),
            ("SERVICE 04", "Business Suggestion & Planning", "Practical guidance to help you turn a rough idea into a clear, cost-effective software plan.", "Choosing the right tech & budget\nFeature roadmap & scope clarity\nDigital workflow suggestions", "Consulting", "Planning"),
            ("SERVICE 05", "Maintenance & Ongoing Support", "Long-term reliability after launch—keeping your websites and software running smoothly.", "Website updates, backups & security\nSoftware bug fixes & additions\nDatabase tuning & hosting support", "Maintenance", "Support"),
        ]
        for idx, (badge, title, desc, feat, t1, t2) in enumerate(services, start=1):
            ServiceItem.objects.create(badge_label=badge, title=title, description=desc, features=feat, tag_primary=t1, tag_secondary=t2, display_order=idx)

    if not ProjectStage.objects.exists():
        stages = [
            (1, "Discovery", "Discuss your goal, share business suggestions, and map the right software path."),
            (2, "Proposal", "Clear feature list, timeline, and transparent upfront cost estimate."),
            (3, "Blueprint", "Design page layouts, database models, and architecture before coding."),
            (4, "Development", "Write clean, secure code module by module with regular progress updates."),
            (5, "Testing & QA", "Verify security, speed, and real workflows, then share a live preview."),
            (6, "Maintenance", "Deploy live with clear documentation and ongoing maintenance support."),
        ]
        for num, title, desc in stages:
            ProjectStage.objects.create(stage_number=num, title=title, description=desc)

    if not AboutContent.objects.exists():
        AboutContent.objects.create(
            heading="Helping People Build Their Own Software & Hardware",
            paragraph_1="Many students, small businesses, and working professionals need custom websites and software tools, yet find large agencies too slow or complicated.",
            paragraph_2="We started Viswik with one clear focus: to listen carefully to each client's demand and deliver custom software, websites, and applications in an organized, honest, and easy-to-use manner.",
        )


def _is_staff(user):
    return user.is_authenticated and user.is_staff


def admin_login(request):
    if _is_staff(request.user):
        return redirect("viswik_admin")

    # Ensure Render env-configured admin user exists on first login attempt
    env_user = os.environ.get("ADMIN_USERNAME", "").strip()
    env_pass = os.environ.get("ADMIN_PASSWORD", "").strip()
    if env_user and env_pass:
        User = get_user_model()
        u, _ = User.objects.get_or_create(
            username=env_user,
            defaults={"email": "contact@viswik.in", "is_staff": True, "is_superuser": True},
        )
        if not u.is_staff or not u.check_password(env_pass):
            u.is_staff = True
            u.is_superuser = True
            u.set_password(env_pass)
            u.save()

    if request.method == "POST":
        identifier = (request.POST.get("username") or "").strip()
        password = request.POST.get("password") or ""

        # Allow login with either Username OR Email
        User = get_user_model()
        login_username = identifier
        if "@" in identifier:
            matched = User.objects.filter(email__iexact=identifier, is_staff=True).first()
            if matched:
                login_username = matched.username

        user = authenticate(request, username=login_username, password=password)
        if user is not None and user.is_staff:
            login(request, user)
            return redirect("viswik_admin")
        messages.error(request, "Invalid username/email or password, or account lacks staff access.")

    return render(request, "admin_panel/login.html")


@require_POST
def admin_logout(request):
    logout(request)
    return redirect("viswik_admin_login")


@login_required
@user_passes_test(_is_staff)
def admin_dashboard(request):
    _seed_defaults_if_empty()
    tab = request.GET.get("tab", "inquiries")
    edit_id = request.GET.get("edit")

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "add_testimonial":
            obj = Testimonial.objects.create(
                name=request.POST.get("name", "").strip(),
                occupation=request.POST.get("occupation", "").strip(),
                country=request.POST.get("country", "").strip() or "India",
                initials=(request.POST.get("initials", "VW").strip() or "VW")[:4].upper(),
                rating=request.POST.get("rating", "5.0").strip() or "5.0",
                quote=request.POST.get("quote", "").strip(),
                image_file=request.FILES.get("image_file"),
                video_file=request.FILES.get("video_file"),
                is_active=True,
            )
            _save_multiple_media(request, "testimonial", obj.pk)
            messages.success(request, "Testimonial added successfully.")
            return redirect("/admin/?tab=testimonials")

        if action == "add_portfolio":
            raw_cat = request.POST.get("category", "software").strip()
            valid_cats = ("software", "application", "hardware", "both")
            obj = PortfolioProject.objects.create(
                sequence_label=request.POST.get("sequence_label", "PROJECT").strip(),
                title=request.POST.get("title", "").strip(),
                summary=request.POST.get("summary", "").strip(),
                client_type=request.POST.get("client_type", "Client").strip(),
                deliverables=request.POST.get("deliverables", "Web App").strip(),
                category=raw_cat if raw_cat in valid_cats else "software",
                sector_tag=request.POST.get("sector_tag", "Software").strip(),
                image_file=request.FILES.get("image_file"),
                video_file=request.FILES.get("video_file"),
            )
            _save_multiple_media(request, "portfolio", obj.pk)
            messages.success(request, "Portfolio item added successfully.")
            return redirect("/admin/?tab=portfolio")

        if action == "add_showcase":
            obj = HomeSolutionShowcase.objects.create(
                title=request.POST.get("title", "").strip(),
                description=request.POST.get("description", "").strip(),
                highlight_points=request.POST.get("highlight_points", "").strip(),
                image_file=request.FILES.get("image_file"),
            )
            _save_multiple_media(request, "showcase", obj.pk)
            messages.success(request, "Home showcase item added successfully.")
            return redirect("/admin/?tab=showcase")

        if action == "add_service":
            ServiceItem.objects.create(
                badge_label=request.POST.get("badge_label", "").strip(),
                title=request.POST.get("title", "").strip(),
                description=request.POST.get("description", "").strip(),
                features=request.POST.get("features", "").strip(),
                tag_primary=request.POST.get("tag_primary", "").strip(),
                tag_secondary=request.POST.get("tag_secondary", "").strip(),
            )
            messages.success(request, "Service added successfully.")
            return redirect("/admin/?tab=services")

        if action == "add_stage":
            ProjectStage.objects.create(
                stage_number=int(request.POST.get("stage_number") or 1),
                title=request.POST.get("title", "").strip(),
                description=request.POST.get("description", "").strip(),
            )
            messages.success(request, "Project stage saved.")
            return redirect("/admin/?tab=stages")

        if action == "add_blog":
            img_file = request.FILES.get("image_file")
            data_uri = ""
            if img_file and img_file.size <= 5 * 1024 * 1024:
                ctype = (getattr(img_file, "content_type", "") or "").lower()
                mime = ctype if ctype.startswith("image/") else "image/jpeg"
                data_uri = f"data:{mime};base64,{base64.b64encode(img_file.read()).decode('ascii')}"
                img_file.seek(0)
            BlogPost.objects.create(
                title=request.POST.get("title", "").strip(),
                category=request.POST.get("category", "Update").strip() or "Update",
                author=request.POST.get("author", "Viswik Team").strip() or "Viswik Team",
                tags=request.POST.get("tags", "").strip()[:250],
                excerpt=request.POST.get("excerpt", "").strip()[:280],
                content=request.POST.get("content", "").strip(),
                image_url=request.POST.get("image_url", "").strip(),
                image_file=img_file,
                image_data_uri=data_uri,
                external_links=request.POST.get("external_links", "").strip(),
                is_featured=request.POST.get("is_featured") == "on",
            )
            messages.success(request, "Blog post published to Latest @ Viswik.")
            return redirect("/admin/?tab=blogs")

        if action == "save_about":
            about_obj = AboutContent.objects.first() or AboutContent()
            about_obj.heading = request.POST.get("heading", "").strip()
            about_obj.paragraph_1 = request.POST.get("paragraph_1", "").strip()
            about_obj.paragraph_2 = request.POST.get("paragraph_2", "").strip()
            about_obj.save()
            messages.success(request, "About page content updated.")
            return redirect("/admin/?tab=about")

        if action == "edit_item":
            model_name = request.POST.get("model_name")
            pk = request.POST.get("pk")
            if model_name == "testimonial":
                obj = get_object_or_404(Testimonial, pk=pk)
                obj.name = request.POST.get("name", obj.name).strip()
                obj.occupation = request.POST.get("occupation", obj.occupation).strip()
                obj.country = request.POST.get("country", obj.country).strip()
                obj.rating = request.POST.get("rating", obj.rating).strip() or "5.0"
                obj.quote = request.POST.get("quote", obj.quote).strip()
                if request.FILES.get("image_file"):
                    obj.image_file = request.FILES.get("image_file")
                if request.FILES.get("video_file"):
                    obj.video_file = request.FILES.get("video_file")
                if _has_new_media(request):
                    obj.image_file = None
                    obj.video_file = None
                obj.save()
                _save_multiple_media(request, "testimonial", obj.pk, replace=True)
                messages.success(request, "Testimonial updated.")
                return redirect("/admin/?tab=testimonials")
            if model_name == "portfolio":
                obj = get_object_or_404(PortfolioProject, pk=pk)
                obj.title = request.POST.get("title", obj.title).strip()
                obj.summary = request.POST.get("summary", obj.summary).strip()
                raw_cat = request.POST.get("category", obj.category).strip()
                if raw_cat in ("software", "application", "hardware", "both"):
                    obj.category = raw_cat
                obj.sector_tag = request.POST.get("sector_tag", obj.sector_tag).strip()
                if request.FILES.get("image_file"):
                    obj.image_file = request.FILES.get("image_file")
                if request.FILES.get("video_file"):
                    obj.video_file = request.FILES.get("video_file")
                if _has_new_media(request):
                    obj.image_file = None
                    obj.video_file = None
                obj.save()
                _save_multiple_media(request, "portfolio", obj.pk, replace=True)
                messages.success(request, "Portfolio item updated.")
                return redirect("/admin/?tab=portfolio")
            if model_name == "showcase":
                obj = get_object_or_404(HomeSolutionShowcase, pk=pk)
                obj.title = request.POST.get("title", obj.title).strip()
                obj.description = request.POST.get("description", obj.description).strip()
                obj.highlight_points = request.POST.get("highlight_points", obj.highlight_points).strip()
                if request.FILES.get("image_file"):
                    obj.image_file = request.FILES.get("image_file")
                if _has_new_media(request):
                    obj.image_file = None
                obj.save()
                _save_multiple_media(request, "showcase", obj.pk, replace=True)
                messages.success(request, "Showcase updated.")
                return redirect("/admin/?tab=showcase")
            if model_name == "service":
                obj = get_object_or_404(ServiceItem, pk=pk)
                obj.title = request.POST.get("title", obj.title).strip()
                obj.description = request.POST.get("description", obj.description).strip()
                obj.features = request.POST.get("features", obj.features).strip()
                obj.save()
                messages.success(request, "Service updated.")
                return redirect("/admin/?tab=services")
            if model_name == "blog":
                obj = get_object_or_404(BlogPost, pk=pk)
                obj.title = request.POST.get("title", obj.title).strip()
                obj.category = request.POST.get("category", obj.category).strip() or "Update"
                obj.author = request.POST.get("author", obj.author).strip() or "Viswik Team"
                obj.tags = request.POST.get("tags", obj.tags).strip()[:250]
                obj.excerpt = request.POST.get("excerpt", obj.excerpt).strip()[:280]
                obj.content = request.POST.get("content", obj.content).strip()
                obj.image_url = request.POST.get("image_url", obj.image_url).strip()
                obj.external_links = request.POST.get("external_links", obj.external_links).strip()
                obj.is_featured = request.POST.get("is_featured") == "on"
                img_file = request.FILES.get("image_file")
                if img_file:
                    obj.image_file = img_file
                    if img_file.size <= 5 * 1024 * 1024:
                        ctype = (getattr(img_file, "content_type", "") or "").lower()
                        mime = ctype if ctype.startswith("image/") else "image/jpeg"
                        obj.image_data_uri = f"data:{mime};base64,{base64.b64encode(img_file.read()).decode('ascii')}"
                        img_file.seek(0)
                obj.save()
                messages.success(request, "Blog post updated.")
                return redirect("/admin/?tab=blogs")
            if model_name == "stage":
                obj = get_object_or_404(ProjectStage, pk=pk)
                obj.stage_number = int(request.POST.get("stage_number") or obj.stage_number)
                obj.title = request.POST.get("title", obj.title).strip()
                obj.description = request.POST.get("description", obj.description).strip()
                obj.save()
                messages.success(request, "Stage updated.")
                return redirect("/admin/?tab=stages")

    edit_obj = None
    if edit_id:
        edit_map = {
            "testimonials": Testimonial,
            "portfolio": PortfolioProject,
            "showcase": HomeSolutionShowcase,
            "services": ServiceItem,
            "stages": ProjectStage,
            "blogs": BlogPost,
        }
        cls = edit_map.get(tab)
        if cls:
            edit_obj = cls.objects.filter(pk=edit_id).first()

    context = {
        "tab": tab,
        "edit_obj": edit_obj,
        "inquiries": ContactInquiry.objects.all(),
        "careers": CareerApplication.objects.defer("resume_data_uri"),
        "testimonials": Testimonial.objects.all(),
        "portfolio_items": PortfolioProject.objects.all(),
        "showcases": HomeSolutionShowcase.objects.all(),
        "services": ServiceItem.objects.all(),
        "stages": ProjectStage.objects.all(),
        "blogs": BlogPost.objects.defer("image_data_uri"),
        "about_obj": AboutContent.objects.first(),
    }
    return render(request, "admin_panel/dashboard.html", context)


@login_required
@user_passes_test(_is_staff)
@require_POST
def admin_delete_item(request, model_name, pk):
    model_map = {
        "inquiry": (ContactInquiry, "inquiries"),
        "career": (CareerApplication, "careers"),
        "testimonial": (Testimonial, "testimonials"),
        "portfolio": (PortfolioProject, "portfolio"),
        "showcase": (HomeSolutionShowcase, "showcase"),
        "service": (ServiceItem, "services"),
        "stage": (ProjectStage, "stages"),
        "blog": (BlogPost, "blogs"),
    }
    entry = model_map.get(model_name)
    if entry:
        model_cls, tab = entry
        obj = get_object_or_404(model_cls, pk=pk)
        obj.delete()
        messages.success(request, "Item deleted.")
        return redirect(f"/admin/?tab={tab}")
    return redirect("viswik_admin")


@login_required
@user_passes_test(_is_staff)
@require_POST
def admin_bulk_delete(request, model_name):
    model_map = {
        "inquiry": (ContactInquiry, "inquiries"),
        "career": (CareerApplication, "careers"),
        "testimonial": (Testimonial, "testimonials"),
        "portfolio": (PortfolioProject, "portfolio"),
        "showcase": (HomeSolutionShowcase, "showcase"),
        "service": (ServiceItem, "services"),
        "stage": (ProjectStage, "stages"),
        "blog": (BlogPost, "blogs"),
    }
    entry = model_map.get(model_name)
    if entry:
        model_cls, tab = entry
        ids = request.POST.getlist("selected_ids")
        if ids:
            deleted_count, _ = model_cls.objects.filter(pk__in=ids).delete()
            messages.success(request, f"Deleted {deleted_count} selected item(s).")
        return redirect(f"/admin/?tab={tab}")
    return redirect("viswik_admin")


@login_required
@user_passes_test(_is_staff)
@require_POST
def admin_toggle_inquiry(request, pk):
    inquiry = get_object_or_404(ContactInquiry, pk=pk)
    inquiry.is_reviewed = not inquiry.is_reviewed
    inquiry.save()
    return redirect("/admin/?tab=inquiries")


@login_required
@user_passes_test(_is_staff)
def admin_download_resume(request, pk):
    app = get_object_or_404(CareerApplication, pk=pk)
    filename = os.path.basename(app.resume_filename or f"resume-{app.pk}.pdf")
    if app.resume_data_uri and "," in app.resume_data_uri:
        _, b64_part = app.resume_data_uri.split(",", 1)
        pdf_bytes = base64.b64decode(b64_part)
        resp = HttpResponse(pdf_bytes, content_type="application/pdf")
        resp["Content-Disposition"] = f'inline; filename="{filename}"'
        return resp
    if app.resume_file:
        with app.resume_file.open("rb") as f:
            resp = HttpResponse(f.read(), content_type="application/pdf")
            resp["Content-Disposition"] = f'inline; filename="{filename}"'
            return resp
    raise Http404("Resume file not found.")
