from django import forms
from django.utils import timezone
from .models import Booking


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['booking_date', 'start_time', 'end_time', 'purpose']
        widgets = {
            'booking_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'start_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'end_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'purpose': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Project presentation, Coding workshop',
            }),
        }

    def __init__(self, *args, resource=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.resource = resource

    def clean(self):
        cleaned_data = super().clean()
        booking_date = cleaned_data.get('booking_date')
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')

        if booking_date and booking_date < timezone.localdate():
            raise forms.ValidationError('Booking date cannot be in the past.')

        if start_time and end_time and end_time <= start_time:
            raise forms.ValidationError('End time must be after start time.')

        if self.resource and booking_date and start_time and end_time:
            conflict = Booking.objects.filter(
                resource=self.resource,
                booking_date=booking_date,
                status__in=['pending', 'approved'],
                start_time__lt=end_time,
                end_time__gt=start_time,
            ).exists()
            if conflict:
                raise forms.ValidationError('This time slot overlaps with an existing booking.')

        return cleaned_data
