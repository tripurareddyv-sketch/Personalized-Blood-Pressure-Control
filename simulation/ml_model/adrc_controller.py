import numpy as np

class TrackingDifferentiator:
    def __init__(self, r=300, h=0.01):
        self.h = h
        self.r = r
        self.v1 = 0
        self.v2 = 0

    def update(self, reference):
        self.v1 += self.h * self.v2
        a = self.r * (reference - self.v1)
        self.v2 += self.h * a
        return self.v1, self.v2

class ExtendedStateObserver:
    def __init__(self, beta01=40, beta02=300, beta03=500, b0=0.01, h=0.01):
        self.h = h
        self.b0 = b0
        self.z1 = 0
        self.z2 = 0
        self.z3 = 0
        self.beta01 = beta01
        self.beta02 = beta02
        self.beta03 = beta03

    def update(self, y, u):
        e = self.z1 - y
        self.z1 += self.h * (self.z2 - self.beta01 * e)
        self.z2 += self.h * (self.z3 - self.beta02 * e + self.b0 * u)
        self.z3 += self.h * (-self.beta03 * e)
        return self.z1, self.z2, self.z3

class NonlinearStateErrorFeedback:
    def __init__(self, xi1=300, xi2=20):
        self.xi1 = xi1
        self.xi2 = xi2

    def compute(self, v1, v2, z1, z2, z3, b):
        # Clip the error values to avoid overflow
        e1 = np.clip(v1 - z1, -100, 100)
        e2 = np.clip(v2 - z2, -100, 100)

        # Compute control signal
        u0 = self.xi1 * e1 + self.xi2 * e2

        # Final control law with safety clamp
        u = (u0 - z3) / b
        return np.clip(u, 0, 180)  # limit drug infusion rate
