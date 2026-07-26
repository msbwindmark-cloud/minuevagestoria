from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.db.models import Count, Sum


def render_list(request, template, model, queryset=None, extra_context=None, title=None):
    ctx = {
        'title': title or model._meta.verbose_name_plural.title(),
        'object_list': queryset if queryset is not None else model.objects.all(),
        'model_name': model._meta.model_name,
        'app_label': model._meta.app_label,
        'opts': model._meta,
    }
    if extra_context:
        ctx.update(extra_context)
    return render(request, template, ctx)


def render_detail(request, template, model, pk, extra_context=None, title=None):
    obj = get_object_or_404(model, pk=pk)
    ctx = {
        'object': obj,
        'title': title or str(obj),
        'opts': model._meta,
    }
    if extra_context:
        ctx.update(extra_context)
    return render(request, template, ctx)
