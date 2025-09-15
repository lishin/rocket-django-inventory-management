from django.shortcuts import render
from django.contrib.auth.decorators import login_required

from .models import *

def index(request):

  context = {
    'segment': 'dashboard',
  }
  return render(request, "dashboard/index.html", context)

@login_required(login_url='/users/signin/')
def starter(request):

  context = {}
  return render(request, "pages/starter.html", context)

@login_required(login_url='/users/signin/')
def external_charts_view(request):

  context = {
    'segment': 'external_charts',
    'parent' : 'apps',
  }
  return render(request, "pages/external_charts.html", context)
