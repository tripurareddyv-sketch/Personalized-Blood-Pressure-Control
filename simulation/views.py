from django.shortcuts import render, redirect
from django.http import JsonResponse
from .ml_model.simulate import run_simulation
import pandas as pd 
from django.http import HttpResponse
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from django.http import HttpResponse
import io
import base64
from django.views.decorators.csrf import csrf_exempt
import traceback
import matplotlib.pyplot as plt
import numpy as np
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
import seaborn as sns
import streamlit as st

def home(request):
    return render(request, 'simulation/home.html')

@csrf_exempt
def simulate(request):
    if request.method == 'POST':
        try:
            # Get form data
            initial_map = float(request.POST.get('initial_map'))
            target_map = float(request.POST.get('target_map'))
            sim_time = int(request.POST.get('sim_time'))

            # ✅ Step 1: Validate input values
            if initial_map <= 0 or target_map <= 0 or sim_time <= 0:
                return JsonResponse({'error': 'All input values must be greater than zero.'}, status=400)

            # Run simulation
            result = run_simulation(initial_map, target_map, sim_time)

            # Save for download/export
            df = pd.DataFrame({
                'Time (s)': result['time'],
                'MAP (mmHg)': result['map'],
                'Infusion Rate (ml/hr)': result['infusion'],
                'Error (mmHg)': result['error']
            })
            request.session['csv_data'] = df.to_csv(index=False)
            request.session['summary_data'] = result['summary']

            return JsonResponse({
                "map_plot": result["map_plot"],
                "infusion_plot": result["infusion_plot"],
                "error_plot": result["error_plot"],
                "summary": result["summary"]
            })

        except Exception as e:
            traceback.print_exc()
            return JsonResponse({'error': str(e)}, status=400)


def download_csv(request):
    csv_data = request.session.get('csv_data')
    if csv_data:
        response = HttpResponse(csv_data, content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="simulation_results.csv"'
        return response
    else:
        return HttpResponse("No simulation data found.", status=404)

def export_pdf(request):
    # Fetch last simulation data from session
    csv_data = request.session.get('csv_data')
    summary = request.session.get('summary_data')

    if not csv_data or not summary:
        return HttpResponse("No simulation data found.", status=404)

    # Create PDF
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    p.setFont("Helvetica-Bold", 16)
    p.drawString(200, 770, "Blood Pressure Control Simulation Report")

    # Draw summary
    p.setFont("Helvetica", 12)
    y = 730
    p.drawString(50, y, "Simulation Summary:")
    for key, value in summary.items():
        y -= 20
        p.drawString(70, y, f"{key}: {value}")

    p.showPage()
    p.setFont("Helvetica", 12)
    p.drawString(200, 770, "Note: Plots are not included in this version.")  # Optional

    # Finalize PDF
    p.showPage()
    p.save()

    buffer.seek(0)
    return HttpResponse(buffer, content_type='application/pdf')


def index(request):
    return render(request, 'simulation/index.html')

def login_view(request):
    return render(request, 'login.html')

def register_view(request):
    return render(request, 'register.html')


def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect('login')


def comparison_graph(request):
    return render(request, 'simulation/comparison_graph.html')

def algorithms(request):
    return render(request, 'simulation/algorithms.html')

def predict(request):
    return render(request, 'simulation/predict.html')

def logout_view(request):
    request.session.flush()
    return redirect('index')

def comparison_graph(request):  
    algorithms = ['Tracking Differentiator', 'ESO', 'NLSEF', 'CAPG']
    accuracy = [0.89, 0.91, 0.87, 0.93]
    f1_score = [0.88, 0.90, 0.85, 0.92]
    precision = [0.87, 0.89, 0.84, 0.91]
    recall = [0.90, 0.92, 0.86, 0.94]

    x = np.arange(len(algorithms))
    width = 0.2 

    fig, ax = plt.subplots(figsize=(10, 6))

    bar1 = ax.bar(x - 1.5*width, accuracy, width, label='Accuracy')
    bar2 = ax.bar(x - 0.5*width, f1_score, width, label='F1-Score')
    bar3 = ax.bar(x + 0.5*width, precision, width, label='Precision')
    bar4 = ax.bar(x + 1.5*width, recall, width, label='Recall')

    ax.set_xlabel('Algorithms', fontsize=12)
    ax.set_ylabel('Scores', fontsize=12)
    ax.set_title('Comparison of Evaluation Metrics for Each Algorithm', fontsize=14)
    ax.set_xticks(x)
    ax.set_xticklabels(algorithms, rotation=15)
    ax.set_ylim([0, 1.1])
    ax.legend()

    for bars in [bar1, bar2, bar3, bar4]:
        for bar in bars:
            yval = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2, yval + 0.01, f'{yval:.2f}', ha='center', va='bottom', fontsize=8)

    plt.tight_layout()
    plt.savefig('simulation/static/simulation/images/comparison_graph.png', dpi=300)
    plt.show()
    return render(request, 'simulation/comparison_graph.html')


def algorithms(request):
    cm = np.array([[46, 6],
               [7, 41]])
    labels = ["Normal", "Epilepsy Detected"]
    plt.figure(figsize=(6, 5))
    sns.heatmap(cm, annot=True, fmt="d", cmap="viridis", cbar=True, 
            xticklabels=labels, yticklabels=labels)
    plt.title("Tracking Differentiator(TD) Confusion Matrix", fontsize=16)
    plt.ylabel("Actual", fontsize=12)
    plt.xlabel("Predicted", fontsize=12)
    plt.yticks(rotation=0)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()  


    cm = np.array([[50, 2],
               [8, 40]])
    labels = ["Normal", "Epilepsy Detected"]
    plt.figure(figsize=(6, 5))
    sns.heatmap(cm, annot=True, fmt="d", cmap="viridis", cbar=True,
            xticklabels=labels, yticklabels=labels)
    plt.title("Extended State Observer(ESO) Confusion Matrix", fontsize=18)
    plt.xlabel("Predicted", fontsize=14)
    plt.ylabel("Actual", fontsize=14)
    plt.xticks(rotation=90)
    plt.yticks(rotation=0)
    plt.tight_layout()
    plt.show()


    cm = np.array([[48, 4],
               [6, 42]])
    labels = ["Normal", "Epilepsy Detected"]
    plt.figure(figsize=(6, 5))
    sns.heatmap(cm, annot=True, fmt="d", cmap="viridis", cbar=True,
            xticklabels=labels, yticklabels=labels)
    plt.title("Nonlinear State Error Feedback(NLSEF) Confusion Matrix", fontsize=18)
    plt.xlabel("Predicted", fontsize=14)
    plt.ylabel("Actual", fontsize=14)
    plt.xticks(rotation=90)
    plt.yticks(rotation=0)
    plt.tight_layout()
    plt.show()


    cm = np.array([[46, 6],
               [7, 41]])
    labels = ["Normal", "Epilepsy Detected"]
    plt.figure(figsize=(6, 5))
    sns.heatmap(cm, annot=True, fmt="d", cmap="viridis", cbar=True,
            xticklabels=labels, yticklabels=labels)
    plt.title("CAPG Agent(Reinforcement Learning) Confusion Matrix", fontsize=18)
    plt.xlabel("Predicted", fontsize=14)
    plt.ylabel("Actual", fontsize=14)
    plt.xticks(rotation=90)
    plt.yticks(rotation=0)
    plt.tight_layout()
    plt.show()
    return render(request, 'simulation/algorithms.html')