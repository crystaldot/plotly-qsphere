import numpy as np
from plotly_qsphere import plot_qsphere

def random_qubit_state(N):
    dim = 2**N
    # Generate random complex numbers
    real_part = np.random.randn(dim)
    imag_part = np.random.randn(dim)
    state = real_part + 1j * imag_part
    
    # Normalize the state vector
    norm = np.linalg.norm(state)
    normalized_state = state / norm
    
    return normalized_state

# Example usage for a 3-qubit state
psi = random_qubit_state(10)

# Call the Q-sphere plotting function
fig = plot_qsphere(psi,
                 prob_tol=1e-10,
                 phase_offset=True,
                 marker_size=3000,
                 notation='CS',
                 cscale='hsv',
                 show_in_degree=False,
                 title="Q-Sphere using Plotly",
                 Display_Height=600)

# Show the plot (opens in browser or inline in notebooks)
fig.show()