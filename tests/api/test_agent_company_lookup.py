import pytest

from app import db


def bearer_headers(api_token):
    _, plain_token = api_token
    return {'Authorization': f'Bearer {plain_token}'}


def test_company_lookup(client, sample_basic_info, admin_api_token):
    sample_basic_info.公司名稱 = '台灣積體電路製造股份有限公司'
    db.session.commit()

    response = client.get('/agent/companies/2330', headers=bearer_headers(admin_api_token))

    assert response.status_code == 200
    assert response.get_json() == {'ticker': '2330', 'market': 'sii', 'name': '台積電'}


def test_company_with_missing_fields(client, sample_basic_info, admin_api_token):
    sample_basic_info.exchange_type = None
    sample_basic_info.公司簡稱 = None
    db.session.commit()

    response = client.get('/agent/companies/2330', headers=bearer_headers(admin_api_token))

    assert response.status_code == 200
    assert response.get_json() == {'ticker': '2330', 'market': None, 'name': None}


def test_unknown_company(client, admin_api_token):
    response = client.get('/agent/companies/999999', headers=bearer_headers(admin_api_token))
    assert response.status_code == 404


@pytest.mark.parametrize('headers', [{}, {'Authorization': 'Bearer stk_invalid'}])
def test_missing_or_invalid_token(client, headers):
    assert client.get('/agent/companies/999999', headers=headers).status_code == 401


def test_expired_token(client, expired_api_token):
    response = client.get('/agent/companies/999999', headers=bearer_headers(expired_api_token))
    assert response.status_code == 401


def test_user_jwt_forbidden(client, admin_auth_headers):
    assert client.get('/agent/companies/999999', headers=admin_auth_headers).status_code == 403


def test_api_token_without_required_role(client, sample_api_token):
    response = client.get('/agent/companies/999999', headers=bearer_headers(sample_api_token))
    assert response.status_code == 403
