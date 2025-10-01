from django.shortcuts import render, redirect
from .models import Room, Topic, Message
from django.http import HttpResponseRedirect, HttpResponse
from .forms import RoomForm
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db.models import Q
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
# Create your views here.

def loginPage(request):
    page = 'login'

    if request.method == "POST":
        username = request.POST.get('username').lower()
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, "Cridential does not match")
    context = {
        "page":page
    }
    return render(request, "base/login_register.html",context)

def logoutUser(request):
    logout(request)
    return redirect("home")

def registerPage(request):
    page = "register"
    form = UserCreationForm()
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.username = user.username.lower()
            user.save()
            login(request,user)
            return redirect("home")
        else:
            messages.error(request, "An error occured durring registration")
    context = {
        "page":page,
        "form":form
    }
    return render(request, "base/login_register.html", context)

def home(request):
    q = request.GET.get('q') if request.GET.get('q') != None else ''
    rooms = Room.objects.filter(
        Q(topic__name__icontains=q) |
        Q(name__icontains=q) |
        Q(description__icontains=q)
        )
    topcs = Topic.objects.all()
    room_messages = Message.objects.filter(Q(room__topic__name__icontains = q))
    context = {
        "rooms":rooms,
        "topics":topcs,
        "room_messages":room_messages,
    }
    return render(request, "base/home.html", context)

def room(request, pk):
    room = Room.objects.get(id=pk)
    room_messages = room.message_set.all().order_by('-created')
    participants = room.participants.all()
    if request.method == 'POST':
        message = request.POST.get('body')
        room.message_set.create(user=request.user, body=message, room=room)
        room.participants.add(request.user)
        return redirect('room', pk=room.id)
        
    context = {
        "room":room,
        "room_messages":room_messages,
        "participants":participants,
    }
    return render(request, "base/room.html", context)

@login_required(login_url='login')
def createRoom(request):
    form = RoomForm()
    if request.method == 'POST':
        print("ok")
        form = RoomForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('home')
    context = {
        "form":form
    }
    return render(request, "base/room_form.html", context)

@login_required(login_url='login')
def updateRoom(request,pk):
    room = Room.objects.get(id=pk)
    form = RoomForm(instance=room)

    if request.user != room.host:
        return HttpResponse("Your are not allowed here!!")
    if request.method == 'POST':
        form = RoomForm(request.POST, instance=room)
        if form.is_valid():
            form.save()
            return redirect('home')

    context = {
        "form":form
    }
    return render(request, "base/room_form.html", context)

@login_required(login_url='login')
def deleteRoom(request,pk):
    room = Room.objects.get(id=pk)
    if request.user != room.host:
        return HttpResponse("Your are not allowed here!!")
    if request.method == 'POST':
        room.delete()
        return redirect('home')
    context = {
        "obj":room,
    }
    return render(request, "base/delete_room.html", context)

@login_required(login_url='login')
def deleteMessage(request,pk):
    message = Message.objects.get(id=pk)
    if request.user != message.user:
        return HttpResponse("Your are not allowed here!!")
    if request.method == 'POST':
        message.delete()
        return redirect('home')
    context = {
        "obj":message,
    }
    return render(request, "base/delete_room.html", context)