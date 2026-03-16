# Personalized Blood Pressure Control

Personalized blood pressure control by machine learning for remote patient monitoring.
This application provides web-based tools and simulations for monitoring and controlling blood pressure using Machine Learning approaches.

## Technologies Used

- Python 3.9
- Django 4.2.23
- Pandas & Numpy
- Plotly, Matplotlib, Seaborn
- Streamlit
- Reportlab & Openpyxl

## Setup Instructions

1. **Clone the repository:**
   ```bash
   git clone https://github.com/tripurareddyv-sketch/Personalized-Blood-Pressure-Control.git
   cd Personalized-Blood-Pressure-Control
   ```

2. **Install Dependencies:**
   Ensure you have Python 3.9.0 installed, then run the pip commands provided in the `Requirements.txt` file, or simply:
   ```bash
   pip install django==4.2.23 pandas==2.3.1 numpy==2.0.2 plotly==6.2.0 matplotlib==3.9.4 seaborn==0.13.2 reportlab==4.4.3 openpyxl streamlit
   ```

3. **Database Migrations:**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

4. **Run the Application:**
   ```bash
   python manage.py runserver
   ```
   Then, access the application at `http://localhost:8000` via your web browser.
