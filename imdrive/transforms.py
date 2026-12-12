"""Clarke transform: 3 phase (a, b, c) -> 2 axis (alpha, beta)."""
import math


def clarke(a, b, c):
    """abc -> alpha-beta (amplitude invariant)."""
    alpha = (2.0 / 3.0) * (a - 0.5 * b - 0.5 * c)
    beta = (2.0 / 3.0) * (math.sqrt(3) / 2.0) * (b - c)
    return alpha, beta

def park(alpha, beta, theta):
    """alpha-beta -> d-q (frame angle theta par ghoom raha hai)."""
    d = alpha * math.cos(theta) + beta * math.sin(theta)
    q = -alpha * math.sin(theta) + beta * math.cos(theta)
    return d, q



def inv_park(d, q, theta):
    """d-q -> alpha-beta (jhoole se wapas zameen par)."""
    alpha = d * math.cos(theta) - q * math.sin(theta)
    beta = d * math.sin(theta) + q * math.cos(theta)
    return alpha, beta