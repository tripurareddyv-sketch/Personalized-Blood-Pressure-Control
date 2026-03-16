import numpy as np
import plotly.graph_objs as go
from .map_model import MAPModel
from .adrc_controller import TrackingDifferentiator, ExtendedStateObserver, NonlinearStateErrorFeedback
from .capg_agent import CAPGAgent

def run_simulation(initial_map, target_map, sim_time):
    steps = 200
    dt = sim_time / steps

    # Initialize components
    map_model = MAPModel()
    td = TrackingDifferentiator(h=dt)
    eso = ExtendedStateObserver(h=dt)
    agent = CAPGAgent()
    b = 0.01  # Control gain

    # Initial values
    map_vals = [initial_map]
    infusion_vals = [0]
    errors = [target_map - initial_map]

    for t in range(1, steps):
        ref = target_map
        v1, v2 = td.update(ref)

        current_map = map_vals[-1]
        previous_map = map_vals[-2] if t > 1 else current_map
        d_map = (current_map - previous_map) / dt

        state = [current_map, d_map]
        xi1, xi2 = agent.select_action(state)

        z1, z2, z3 = eso.update(current_map, infusion_vals[-1])

        nlsef = NonlinearStateErrorFeedback(xi1=xi1, xi2=xi2)
        u = nlsef.compute(v1, v2, z1, z2, z3, b)

        next_map = current_map - dt * (current_map - target_map) * 0.02 + 0.01 * (u - infusion_vals[-1])
        next_map = np.clip(next_map, 70, 120)

        reward = 1.0 / ((target_map - next_map) ** 2 + 1)

        next_d_map = (next_map - current_map) / dt
        next_state = [next_map, next_d_map]
        agent.train(state, [xi1, xi2], reward, next_state)

        map_vals.append(next_map)
        infusion_vals.append(u)
        errors.append(target_map - next_map)

    # Clean NaN/infs before plotting
    map_vals = np.nan_to_num(map_vals, nan=100.0, posinf=120.0, neginf=70.0)
    infusion_vals = np.nan_to_num(infusion_vals, nan=0.0, posinf=180.0, neginf=0.0)
    errors = np.nan_to_num(errors, nan=0.0)

    time = np.linspace(0, sim_time, steps)

    # Convert to Plotly Figures and then to JSON
    map_fig = go.Figure()
    map_fig.add_trace(go.Scatter(x=time.tolist(), y=map_vals, mode='lines', name='MAP'))
    map_fig.update_layout(title="MAP Over Time", xaxis_title="Time (s)", yaxis_title="MAP (mmHg)")

    infusion_fig = go.Figure()
    infusion_fig.add_trace(go.Scatter(x=time.tolist(), y=infusion_vals, mode='lines', name='Drug Infusion'))
    infusion_fig.update_layout(title="Drug Infusion Rate", xaxis_title="Time (s)", yaxis_title="Infusion Rate (ml/hr)")

    error_fig = go.Figure()
    error_fig.add_trace(go.Scatter(x=time.tolist(), y=errors, mode='lines', name='Error'))
    error_fig.update_layout(title="MAP Error", xaxis_title="Time (s)", yaxis_title="Error (mmHg)")

    summary = {
        "Final MAP": round(map_vals[-1], 2),
        "Average MAP": round(np.mean(map_vals), 2),
        "Max Infusion Rate": round(np.max(infusion_vals), 2),
        "Max Error": round(np.max(np.abs(errors)), 2),
        "Total Time": sim_time
    }

    return {
        "map_plot": map_fig.to_plotly_json(),
        "infusion_plot": infusion_fig.to_plotly_json(),
        "error_plot": error_fig.to_plotly_json(),
        "time": time.tolist(),
        "map": map_vals,
        "infusion": infusion_vals,
        "error": errors,
        "summary": summary
    }
