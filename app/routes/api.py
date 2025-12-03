from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
from .. import db
from ..models import Client, RegistrationKey
from ..utils import generate_uuid

api = Blueprint('api', __name__)

@api.route('/generate_registration_key', methods=['POST'])
def generate_registration_key():
    key = generate_uuid()
    db.session.add(RegistrationKey(key=key))
    db.session.commit()
    return jsonify({'registration_key': key}), 200

@api.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    client_id = data.get('client_id')
    reg_key = data.get('registration_key')

    if not client_id or not reg_key:
        return jsonify({'error': 'Missing client_id or registration_key'}), 400

    key_entry = RegistrationKey.query.filter_by(key=reg_key, used=False).first()
    if not key_entry:
        return jsonify({'error': 'Invalid or used registration key'}), 403

    auth_key = generate_uuid()
    new_client = Client(client_id=client_id, auth_key=auth_key)
    key_entry.used = True

    db.session.add(new_client)
    db.session.commit()

    return jsonify({'message': 'Registered', 'auth_key': auth_key})

@api.route('/keepalive', methods=['POST'])
def keepalive():
    data = request.get_json()
    auth_key = data.get('auth_key')

    client = Client.query.filter_by(auth_key=auth_key).first()
    if not client:
        return jsonify({'error': 'Invalid auth_key'}), 403

    client.last_seen = datetime.utcnow()
    client.status = 'online'
    db.session.commit()

    return jsonify({'message': f'Keepalive received for {client.client_id}'}), 200

@api.route('/clients', methods=['GET'])
def list_clients():
    now = datetime.utcnow()
    timeout = timedelta(seconds=120)

    clients = Client.query.all()
    for c in clients:
        if now - c.last_seen > timeout:
            c.status = 'offline'
    db.session.commit()

    client_list = [
        {'client_id': c.client_id, 'status': c.status, 'auth_key': c.auth_key, 'last_seen': c.last_seen.isoformat()}
        for c in clients
    ]

    keys = RegistrationKey.query.filter_by(used=False).all()
    unused_keys = [k.key for k in keys]

    return jsonify({
        'clients': client_list,
        'unassigned_registration_keys': unused_keys
    })
