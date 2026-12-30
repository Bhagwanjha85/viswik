from django.db import models
from django.utils.text import slugify


class PortfolioProject(models.Model):
    """Completed software, hardware, or combined project shown in Portfolio."""

    CATEGORY_CHOICES = [
        ("software", "Website / Web App"),
        ("application", "Application"),
        ("hardware", "Hardware & Robotics"),
        ("both", "Combined System"),
    ]

    sequence_label = models.CharField(
        max_length=40,
        help_text="Example: 01 / E-COMMERCE",
    )
    title = models.CharField(max_length=160)
    summary = models.TextField()
    client_type = models.CharField(max_length=120)
    deliverables = models.CharField(max_length=160)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="software")
    sector_tag = models.CharField(max_length=60)
    image_file = models.FileField(upload_to="portfolio/images/", blank=True, null=True)
    video_file = models.FileField(upload_to="portfolio/videos/", blank=True, null=True)
    display_order = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["display_order", "id"]

    def media_items(self):
        if hasattr(self, "_cached_media_items"):
            return self._cached_media_items
        rows = list(MediaAsset.objects.filter(section="portfolio", object_id=self.pk).values("id", "media_type"))
        if rows:
            result = [{"media_type": m["media_type"], "url": f"/media-asset/{m['id']}/"} for m in rows]
        elif self.video_file:
            result = [{"media_type": "video", "url": self.video_file.url}]
        elif self.image_file:
            result = [{"media_type": "image", "url": self.image_file.url}]
        else:
            result = []
        self._cached_media_items = result
        return result

    def __str__(self):
        return f"{self.sequence_label} - {self.title}"


class OngoingProject(models.Model):
    """Active project currently being worked on."""

    code = models.CharField(max_length=20, help_text="Example: #PRJ-01")
    title = models.CharField(max_length=160)
    summary = models.CharField(max_length=240)
    field_category = models.CharField(max_length=100)
    solution_type = models.CharField(max_length=80)
    current_stage = models.CharField(max_length=100)
    progress_percent = models.PositiveSmallIntegerField(default=50)
    display_order = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["display_order", "id"]

    def __str__(self):
        return f"{self.code} - {self.title} ({self.progress_percent}%)"


class ContactInquiry(models.Model):
    """Client project inquiry submitted via Contact Us page."""

    CLIENT_CHOICES = [
        ("Student", "Student / Academic Learner"),
        ("Business / Organization", "Business / Organization"),
        ("Working Professional", "Working Professional"),
        ("Government / Semi-Gov", "Government / Semi-Government Body"),
        ("Research Team", "Research / R&D Team"),
    ]

    SOLUTION_CHOICES = [
        ("Website", "Website / Web Portal"),
        ("Custom Software / Application", "Custom Software / Mobile or Desktop App"),
        ("Hardware / Robotics / IoT", "Hardware / Robotics / IoT System"),
        ("Both Software and Hardware", "Both Software & Hardware Combined"),
        ("Consultation / Upgrade", "Consultation / Upgrade Existing System"),
    ]

    SECTOR_CHOICES = [
        ("Education", "Education"),
        ("Business", "Business"),
        ("IT", "IT"),
        ("E-commerce", "E-commerce"),
        ("Manufacturing", "Manufacturing"),
        ("Healthcare", "Healthcare"),
        ("Telecom", "Telecom"),
        ("Government / Semi-government", "Government / Semi-government"),
        ("Robotics", "Robotics"),
        ("Automation", "Automation"),
        ("Research", "Research"),
        ("Other", "Other Field"),
    ]

    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True)
    client_type = models.CharField(max_length=60, choices=CLIENT_CHOICES, default="Student")
    solution_type = models.CharField(
        max_length=80,
        choices=SOLUTION_CHOICES,
        default="Website",
    )
    field_sector = models.CharField(
        max_length=60,
        choices=SECTOR_CHOICES,
        default="Education",
    )
    project_details = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_reviewed = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Contact Inquiries"

    def __str__(self):
        return f"{self.full_name} ({self.solution_type} - {self.field_sector})"


class Testimonial(models.Model):
    """Client testimonial shown in the Our Happy Clients Say carousel."""

    name = models.CharField(max_length=100)
    occupation = models.CharField(max_length=120)
    country = models.CharField(max_length=80, blank=True, default="India")
    initials = models.CharField(max_length=4, help_text="e.g. AK")
    rating = models.CharField(max_length=10, default="5.0")
    quote = models.TextField()
    image_url = models.CharField(max_length=300, blank=True, help_text="Optional image URL or static path")
    video_url = models.CharField(max_length=300, blank=True, help_text="Optional MP4 video URL (overrides image)")
    image_file = models.FileField(upload_to="testimonials/images/", blank=True, null=True)
    video_file = models.FileField(upload_to="testimonials/videos/", blank=True, null=True)
    display_order = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order", "id"]

    def media_items(self):
        if hasattr(self, "_cached_media_items"):
            return self._cached_media_items
        rows = list(MediaAsset.objects.filter(section="testimonial", object_id=self.pk).values("id", "media_type"))
        if rows:
            result = [{"media_type": m["media_type"], "url": f"/media-asset/{m['id']}/"} for m in rows]
        elif self.video_file:
            result = [{"media_type": "video", "url": self.video_file.url}]
        elif self.image_file:
            result = [{"media_type": "image", "url": self.image_file.url}]
        else:
            result = []
        self._cached_media_items = result
        return result

    def country_code(self):
        c = (self.country or "").strip().lower()
        mapping = {
            "india": "in", "in": "in",
            "usa": "us", "us": "us", "united states": "us", "america": "us",
            "uk": "gb", "gb": "gb", "united kingdom": "gb", "england": "gb", "britain": "gb",
            "uae": "ae", "dubai": "ae", "united arab emirates": "ae",
            "canada": "ca", "ca": "ca",
            "australia": "au", "au": "au",
            "germany": "de", "de": "de",
            "france": "fr", "fr": "fr",
            "singapore": "sg", "sg": "sg",
            "japan": "jp", "jp": "jp",
            "china": "cn", "cn": "cn",
            "nepal": "np", "np": "np",
            "bangladesh": "bd", "bd": "bd",
            "sri lanka": "lk", "lk": "lk",
            "pakistan": "pk", "pk": "pk",
            "russia": "ru", "ru": "ru",
            "brazil": "br", "br": "br",
            "south africa": "za", "za": "za",
            "saudi arabia": "sa", "ksa": "sa",
            "italy": "it", "it": "it",
            "spain": "es", "es": "es",
            "netherlands": "nl", "nl": "nl",
            "new zealand": "nz", "nz": "nz",
        }
        return mapping.get(c, c if len(c) == 2 and c.isalpha() else "in")

    def star_icons(self):
        try:
            count = int(round(float(self.rating or 5)))
        except (TypeError, ValueError):
            count = 5
        count = max(1, min(5, count))
        return ("★" * count) + ("☆" * (5 - count))

    def __str__(self):
        return f"{self.name} ({self.occupation})"


class HomeSolutionShowcase(models.Model):
    """Editable items for Home page 'Software & Digital Solutions Built to Order'."""

    title = models.CharField(max_length=160)
    description = models.TextField()
    highlight_points = models.TextField(
        blank=True,
        help_text="One point per line (e.g. Websites & Portals: Business and personal websites)",
    )
    image_url = models.CharField(
        max_length=300,
        default="/static/images/project-web.svg",
        help_text="Image URL or /static/... path",
    )
    image_file = models.FileField(upload_to="home_showcase/", blank=True, null=True)
    display_order = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["display_order", "id"]
        verbose_name = "Home Solution Showcase"
        verbose_name_plural = "Home Solution Showcases"

    def points_list(self):
        return [line.strip() for line in self.highlight_points.splitlines() if line.strip()]

    def media_items(self):
        if hasattr(self, "_cached_media_items"):
            return self._cached_media_items
        rows = list(MediaAsset.objects.filter(section="showcase", object_id=self.pk).values("id", "media_type"))
        if rows:
            result = [{"media_type": m["media_type"], "url": f"/media-asset/{m['id']}/"} for m in rows]
        elif self.image_file:
            result = [{"media_type": "image", "url": self.image_file.url}]
        else:
            result = []
        self._cached_media_items = result
        return result

    def __str__(self):
        return self.title


class ServiceItem(models.Model):
    """Editable service cards for Our Services page."""

    badge_label = models.CharField(max_length=60, blank=True, help_text="e.g. SERVICE 01")
    title = models.CharField(max_length=140)
    description = models.TextField()
    features = models.TextField(blank=True, help_text="One bullet point per line")
    tag_primary = models.CharField(max_length=40, blank=True)
    tag_secondary = models.CharField(max_length=40, blank=True)
    display_order = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["display_order", "id"]

    def features_list(self):
        return [line.strip() for line in self.features.splitlines() if line.strip()]

    def __str__(self):
        return self.title


class ProjectStage(models.Model):
    """Editable stages for 'Six Clear Stages of Every Project'."""

    stage_number = models.PositiveSmallIntegerField(default=1)
    title = models.CharField(max_length=100)
    description = models.TextField()

    class Meta:
        ordering = ["stage_number", "id"]

    def __str__(self):
        return f"Stage {self.stage_number}: {self.title}"


class AboutContent(models.Model):
    """Editable content for 'About Our Business & Purpose'."""

    heading = models.CharField(max_length=180, default="Helping People Build Their Own Software & Hardware")
    paragraph_1 = models.TextField()
    paragraph_2 = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "About Page Content"
        verbose_name_plural = "About Page Content"

    def __str__(self):
        return self.heading


class MediaAsset(models.Model):
    """Multiple uploaded images or videos linked to Testimonials, Portfolio, or Home Showcase."""

    SECTION_CHOICES = [
        ("testimonial", "Testimonial"),
        ("portfolio", "Portfolio"),
        ("showcase", "Home Showcase"),
    ]
    MEDIA_TYPES = [
        ("image", "Image"),
        ("video", "Video"),
    ]

    section = models.CharField(max_length=20, choices=SECTION_CHOICES)
    object_id = models.PositiveIntegerField()
    media_type = models.CharField(max_length=10, choices=MEDIA_TYPES, default="image")
    file = models.FileField(upload_to="uploads/%Y/%m/", blank=True, null=True)
    external_url = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.section} #{self.object_id} ({self.media_type})"


class CareerApplication(models.Model):
    """Job/Internship applications submitted via the Careers page."""

    ROLE_TYPE_CHOICES = [
        ("internship", "Internship"),
        ("full_time", "Full-Time"),
    ]

    DURATION_CHOICES = [
        ("45 Days", "45 Days"),
        ("2 Months", "2 Months"),
        ("3 Months", "3 Months"),
        ("6 Months", "6 Months"),
    ]

    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=40)
    position = models.CharField(max_length=120, default="Software Sales and Marketing Intern")
    role_type = models.CharField(max_length=20, choices=ROLE_TYPE_CHOICES, default="internship")
    duration = models.CharField(max_length=30, choices=DURATION_CHOICES, blank=True, default="2 Months")
    previous_experience = models.CharField(max_length=240, blank=True)
    college_or_city = models.CharField(max_length=160, blank=True)
    portfolio_or_resume_url = models.CharField(max_length=400, blank=True)
    resume_file = models.FileField(upload_to="resumes/%Y/%m/", blank=True, null=True)
    resume_filename = models.CharField(max_length=255, blank=True)
    resume_data_uri = models.TextField(blank=True)
    cover_note = models.TextField(blank=True)
    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-applied_at"]

    def __str__(self):
        detail = self.duration if self.role_type == "internship" else (self.previous_experience or "Full-Time")
        return f"{self.full_name} — {self.position} ({detail})"


class BlogPost(models.Model):
    """Blog posts displayed in 'Latest @ Viswik' on Home and full detail pages."""

    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    category = models.CharField(max_length=50, default="Update")
    author = models.CharField(max_length=120, default="Viswik Team")
    tags = models.CharField(
        max_length=250,
        blank=True,
        help_text="Comma-separated tags (e.g. Web Development, Django, SEO)",
    )
    excerpt = models.CharField(max_length=280, blank=True)
    content = models.TextField()
    likes_count = models.PositiveIntegerField(default=0)
    image_file = models.FileField(upload_to="blog/", blank=True, null=True)
    image_url = models.CharField(max_length=300, blank=True)
    image_data_uri = models.TextField(blank=True)
    external_links = models.TextField(
        blank=True,
        help_text="One link per line (e.g. Read Docs | https://example.com or just https://example.com)",
    )
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-is_featured", "-created_at", "-id"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:180] or "post"
            slug = base
            counter = 2
            while BlogPost.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def display_image(self):
        if self.image_url:
            return self.image_url
        if self.image_data_uri or self.image_file:
            return f"/blog-image/{self.pk}/"
        return "/static/images/service-erp.jpg"

    def links_list(self):
        items = []
        for raw in (self.external_links or "").splitlines():
            line = raw.strip()
            if not line:
                continue
            if "|" in line:
                label, url = [p.strip() for p in line.split("|", 1)]
                if url:
                    items.append({"label": label or url, "url": url})
            elif line.startswith(("http://", "https://", "/")):
                items.append({"label": line, "url": line})
        return items

    def tags_list(self):
        return [t.strip() for t in (self.tags or "").split(",") if t.strip()]

    def __str__(self):
        return f"{self.category}: {self.title}"


class BlogFeedback(models.Model):
    """Reader feedback / comments submitted on blog detail pages."""

    post = models.ForeignKey(BlogPost, on_delete=models.CASCADE, related_name="feedbacks")
    name = models.CharField(max_length=120)
    email = models.EmailField(blank=True)
    rating = models.PositiveSmallIntegerField(default=5)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.name} ({self.rating}/5) on {self.post.title}"
