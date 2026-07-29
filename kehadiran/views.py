from django.shortcuts import redirect, render

from .forms import CheckinForm


def checkin(request):
    if request.method == 'POST':
        form = CheckinForm(request.POST)
        if form.is_valid():
            kehadiran = form.save()
            return render(request, 'kehadiran/sukses.html', {
                'kehadiran': kehadiran,
            })
    else:
        form = CheckinForm()

    return render(request, 'kehadiran/checkin.html', {
        'form': form,
    })
