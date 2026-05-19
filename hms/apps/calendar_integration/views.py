import json
import os
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings


def _get_flow():
    from google_auth_oauthlib.flow import Flow
    flow = Flow.from_client_secrets_file(
        settings.GOOGLE_CLIENT_SECRETS_FILE,
        scopes=settings.GOOGLE_CALENDAR_SCOPES,
        redirect_uri=settings.GOOGLE_REDIRECT_URI,
    )
    return flow


@login_required
def google_connect(request):
    os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'
    try:
        flow = _get_flow()
        auth_url, state = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true',
            prompt='consent',
        )
        request.session['google_oauth_state'] = state
        return redirect(auth_url)
    except Exception as e:
        messages.error(request, f'Error connecting to Google: {e}')
        return redirect('/dashboard/')


@login_required
def oauth2_callback(request):
    os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'
    try:
        flow = _get_flow()
        authorization_response = request.build_absolute_uri().replace('https://', 'http://')
        flow.fetch_token(authorization_response=authorization_response)
        creds = flow.credentials
        token_data = {
            'token': creds.token,
            'refresh_token': creds.refresh_token,
            'client_id': creds.client_id,
            'client_secret': creds.client_secret,
        }
        request.user.google_calendar_token = json.dumps(token_data)
        request.user.google_calendar_connected = True
        request.user.save(update_fields=['google_calendar_token', 'google_calendar_connected'])
        messages.success(request, 'Google Calendar connected!')
    except Exception as e:
        messages.error(request, f'Failed: {e}')
    return redirect('/dashboard/')


@login_required
def google_disconnect(request):
    if request.method == 'POST':
        request.user.google_calendar_token = None
        request.user.google_calendar_connected = False
        request.user.save(update_fields=['google_calendar_token', 'google_calendar_connected'])
        messages.success(request, 'Google Calendar disconnected.')
    return redirect('/dashboard/')
