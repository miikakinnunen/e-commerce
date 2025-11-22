from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings

def send_order_cancellation_email(order):
    subject = f"Your Order #{order.id} Has Been Cancelled"
    from_email = settings.DEFAULT_FROM_EMAIL
    to = [order.email]
    context = {"order": order}

    text_content = render_to_string("emails/order_cancelled.txt", context)
    html_content = render_to_string("emails/order_cancelled.html", context)

    email = EmailMultiAlternatives(subject, text_content, from_email, to)
    email.attach_alternative(html_content, "text/html")
    email.send()

def send_tracking_number_email(order):
    subject = f"Your Order #{order.id} Has Been Shipped"
    from_email = settings.DEFAULT_FROM_EMAIL
    to = [order.email]
    context = {"order": order}

    text_content = render_to_string("emails/order_shipped.txt", context)
    html_content = render_to_string("emails/order_shipped.html", context)

    email = EmailMultiAlternatives(subject, text_content, from_email, to)
    email.attach_alternative(html_content, "text/html")
    email.send()
