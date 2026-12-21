from flask import Blueprint, g, jsonify

from app.basic_information.basic_information_services import BasicInformationServices
from app.decorators.auth import api_auth_required


agent = Blueprint('agent', __name__)


@agent.get('/companies/<string:ticker>')
@api_auth_required
def get_company(ticker):
    if g.auth_type != 'api_token':
        return jsonify(error='Stocker API token required'), 403

    company = BasicInformationServices().get_basic_information(ticker)
    if company is None:
        return jsonify(error='Company not found'), 404

    return jsonify(ticker=company.id, market=company.exchange_type, name=company.公司簡稱)
