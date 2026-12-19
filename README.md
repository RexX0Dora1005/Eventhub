# EventHub Backend (DTI412 practice)
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate && python manage.py createsuperuser && python manage.py runserver
Endpoints: /api/events/ , /api/categories/  (filters: ?category=webdev&min_price=10&max_price=50&search=django&ordering=price)
