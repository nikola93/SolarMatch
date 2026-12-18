from django.shortcuts import render

TEMPLATE_ROOT = "test_app/"

def hello(request):
    context = {"name": "Nikola"}
    return render(request, "test_app/hello.html", context)


def home(request):
    context = {"url": "homepage"}
    return render(request, TEMPLATE_ROOT+"index.html", context)
