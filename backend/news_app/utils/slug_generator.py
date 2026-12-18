from django.utils.text import slugify


def unique_slug(model, text, instance=None, max_length=255):
    """Return a slug for `text` that is unique within `model` (adds -2, -3, ... if needed)."""
    base = (slugify(text) or "post")[: max_length - 8]
    slug, n = base, 2
    qs = model.objects.all()
    if instance is not None and instance.pk:
        qs = qs.exclude(pk=instance.pk)
    while qs.filter(slug=slug).exists():
        slug = f"{base}-{n}"
        n += 1
    return slug
