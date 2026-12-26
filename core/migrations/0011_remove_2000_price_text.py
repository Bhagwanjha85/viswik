import re
from django.db import migrations


def _clean_price_text(text):
    if not text:
        return text
    s = text
    s = s.replace(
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
    s = re.sub(r"\s{2,}", " ", s).strip()
    return s


def remove_price_text(apps, schema_editor):
    ServiceItem = apps.get_model("core", "ServiceItem")
    for obj in ServiceItem.objects.all():
        changed = False
        for field in ("badge_label", "description", "features", "tag_primary", "tag_secondary"):
            old = getattr(obj, field, "") or ""
            new = _clean_price_text(old)
            if new != old:
                setattr(obj, field, new)
                changed = True
        if changed:
            obj.save()

    Testimonial = apps.get_model("core", "Testimonial")
    for obj in Testimonial.objects.all():
        old = obj.quote or ""
        new = _clean_price_text(old)
        if new != old:
            obj.quote = new
            obj.save()

    HomeSolutionShowcase = apps.get_model("core", "HomeSolutionShowcase")
    for obj in HomeSolutionShowcase.objects.all():
        changed = False
        for field in ("description", "highlight_points"):
            old = getattr(obj, field, "") or ""
            new = _clean_price_text(old)
            if new != old:
                setattr(obj, field, new)
                changed = True
        if changed:
            obj.save()

    ProjectStage = apps.get_model("core", "ProjectStage")
    for obj in ProjectStage.objects.all():
        old = obj.description or ""
        new = _clean_price_text(old)
        if new != old:
            obj.description = new
            obj.save()


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0010_alter_portfolioproject_category"),
    ]

    operations = [
        migrations.RunPython(remove_price_text, migrations.RunPython.noop),
    ]
