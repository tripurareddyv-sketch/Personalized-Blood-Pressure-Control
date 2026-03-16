import numpy as np

class MAPModel:
    def __init__(self, sp=0.2, lp1=1.0, lp2=2.0, lp3=3.0, delta_p=0.5, theta_p=2.0):
        self.sp = sp
        self.lp1 = lp1
        self.lp2 = lp2
        self.lp3 = lp3
        self.delta_p = delta_p
        self.theta_p = theta_p

    def simulate(self, infusion_rate, time_step, initial_bp=150):
        """
        Simulates the MAP over time given the drug infusion rate signal.
        For now: returns a simplified simulation with exponential decay to target MAP.
        """
        n = len(infusion_rate)
        map_values = np.zeros(n)
        map_values[0] = initial_bp

        for t in range(1, n):
            delta = self.sp * (infusion_rate[t-1] - infusion_rate[t-2] if t > 1 else infusion_rate[t-1])
            map_values[t] = map_values[t-1] - time_step * delta
            # Clip values between 70 and 120 mmHg
            map_values[t] = np.clip(map_values[t], 70, 120)

        return map_values
