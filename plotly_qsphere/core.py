import numpy as np
from math import comb
import plotly.graph_objects as go

def plot_qsphere(statevector,
                 prob_tol=1e-10,
                 phase_offset=True,
                 marker_size=100,
                 notation='CS',
                 cscale='hsv',
                 show_in_degree=False,
                 title="Q-Sphere using Plotly",
                 Display_Height=600):
    """
    Visualize a quantum statevector on a Q-sphere using Plotly 3D graphics.

    The Q-sphere provides a geometric interpretation of quantum states where:
    - Each basis state is plotted at a point on surface of the unit translucent sphere with a spherical marker.
        - All basis states with equal Hamming weights are placed in a single ring.
        - The angular position of the basis states within the ring is determined combinatorially.
    - The marker size reflects measurement probability.
    - The marker color encodes phase information.

    Parameters
    ----------
    statevector : np.ndarray
        Complex 1D array of size 2^n representing an n-qubit statevector.

    prob_tol : float, optional
        Minimum probability threshold for including a basis state in the plot. States with probabilities below
        this value are excluded for visual clarity (default: 1e-10).

    phase_offset : bool, optional
        If True, re-centers all phases relative to the first non-zero amplitude to improve visual clarity (default: True).

    marker_size : float, optional
        Scaling factor for marker sizes, which are proportional to the probability amplitudes (default: 300).

    notation : str, optional
        Format for displaying qubit bitstrings. Options include:
            - 'CS': Classical notation (leftmost = most significant bit).
            - 'Physics': Physics notation (rightmost = most significant bit).
            - 'CS_GroupBits_n': Group bits in left-to-right chunks of size n.
            - 'Physics_GroupBits_n': Same as above, but reverse bit order first.

    cscale : str, optional
        Color scale for phase encoding. Must be a valid Plotly color scale (default: 'hsv').
        Examples:
            - Circular: 'hsv', 'icefire', 'edge'
            - Perceptually uniform: 'viridis', 'plasma', 'inferno', 'magma'
            - Bright/sequential: 'turbo', 'rainbow', 'jet'
        See full list: https://plotly.com/python/builtin-colorscales/

    show_in_degree : bool, optional
        If True, phase values are displayed and colored in degrees (range: [-180°, 180°]).
        Otherwise, radians are used (range: [-π, π]) (default: False).

    title : str, optional
        Title of the Q-sphere plot (default: "Q-Sphere using Plotly").

    Display_Height : int, optional
        Height of the rendered figure in pixels (default: 600).

    Returns
    -------
    plotly.graph_objects.Figure
        A Plotly Figure object representing the Q-sphere, ready for display or embedding.
    """

    # Validate that the statevector length is a power of 2
    dim = len(statevector)
    if dim == 0 or (dim & (dim - 1)) != 0:
        raise ValueError("Invalid Qubit State: Dimension of the statevector is not a power of 2.")

    num_qubits = int(np.log2(dim))  # Number of qubits from dimension

    # Filter out states below the probability tolerance
    probs = np.abs(statevector) ** 2
    indices = np.where(probs > prob_tol)[0]  # Indices of significant states
    statevector = statevector[indices]       # Filter amplitudes
    probs = probs[indices]                   # Filter probabilities

    # Generate bitstrings for surviving indices
    bitstrings = [bin(i)[2:].zfill(num_qubits) for i in indices]

    # Compute 3D coordinates based on bitstrings
    coords = []
    for bit_str in bitstrings:
        ones_pos = [pos for pos, char in enumerate(bit_str) if char == "1"]
        num_ones = len(ones_pos)

        # Distance from rightmost bit (used for combinatorial circular index)
        pos_left = [num_qubits - 1 - pos for pos in ones_pos]
        circ_index = sum(comb(pos_left[i], num_ones - i) for i in range(num_ones))

        # Layer (vertical) and circular (horizontal) angles
        theta = np.pi * (num_ones / num_qubits)
        phi = 2 * np.pi * (circ_index / comb(num_qubits, num_ones))

        # Convert spherical coordinates to Cartesian
        x = np.sin(theta) * np.cos(phi)
        y = np.sin(theta) * np.sin(phi)
        z = np.cos(theta)
        coords.append((x, y, z))

    # Unpack coordinates for Plotly
    xs, ys, zs = zip(*coords)
    marker_sizes = marker_size * probs  # Marker sizes scaled by probability

    # Compute phase of amplitudes
    phases = np.angle(statevector, deg=show_in_degree)
    if phase_offset:
        phases = phases - phases[0]  # Center around first phase
    
        if show_in_degree:
            # Efficient wrap to [-180, 180]
            phases = np.where(phases < -180, phases + 360, phases)
            phases = np.where(phases > 180, phases - 360, phases)
        else:
            # Efficient wrap to [-π, π]
            phases = np.where(phases < -np.pi, phases + 2*np.pi, phases)
            phases = np.where(phases > np.pi, phases - 2*np.pi, phases)

        

    # Format bitstrings based on notation style
    if notation == 'CS':
        pass  # No change
    elif notation == 'Physics':
        bitstrings = [b[::-1] for b in bitstrings]
    elif notation.startswith("CS_GroupBits_"):
        group_size = int(notation.split("_")[2])
        if group_size <= 0:
            raise ValueError("Group size must be a positive integer.")
        bitstrings = [' '.join([b[i:i + group_size] for i in range(0, num_qubits, group_size)]) for b in bitstrings]
    elif notation.startswith("Physics_GroupBits_"):
        group_size = int(notation.split("_")[2])
        if group_size <= 0:
            raise ValueError("Group size must be a positive integer.")
        bitstrings = [' '.join([b[::-1][i:i + group_size] for i in range(0, num_qubits, group_size)]) for b in bitstrings]
    else:
        raise ValueError("Invalid notation. Use 'CS', 'Physics', 'CS_GroupBits_n', or 'Physics_GroupBits_n' with n (integer) > 0.")

    # Construct hover texts for each point
    hover_texts = [
        f"|{bits}⟩<br>"
        f"Index = {ind}<br>"
        f"Amplitude = {amp:.4f}<br>"
        f"Probability = {prob:.4f}<br>"
        f"Phase = {phs:.4f}"
        for bits, ind, amp, prob, phs in zip(bitstrings, indices, statevector, probs, phases)
    ]

    # Define marker appearance based on phase format
    if show_in_degree:
        marker_dict = dict(
            size=marker_sizes,
            color=phases,
            colorscale=cscale,
            cmin=-180,
            cmax=180,
            line=dict(width=1, color='black'),
            opacity=0.9,
            colorbar=dict(
                title="Phase",
                tickvals=[-180, -90, 0, 90, 180],
                ticktext=["−180°", "-90°", "0", "90°", "180°"]
            )
        )
    else:
        marker_dict = dict(
            size=marker_sizes,
            color=phases,
            colorscale=cscale,
            cmin=-np.pi,
            cmax=np.pi,
            line=dict(width=1, color='black'),
            opacity=0.9,
            colorbar=dict(
                title="Phase",
                tickvals=[-np.pi, -np.pi / 2, 0, np.pi / 2, np.pi],
                ticktext=["−π", "−π/2", "0", "π/2", "π"]
            )
        )

    # Create 3D scatter plot for the statevector
    fig = go.Figure()
    fig.add_trace(
        go.Scatter3d(
            x=xs, y=ys, z=zs,
            mode='markers',
            hovertext=hover_texts,
            hoverinfo='text',
            showlegend=False,
            marker=marker_dict
        )
    )

    # Draw transparent unit sphere for reference
    theta_mesh, phi_mesh = np.mgrid[0.0:np.pi:50j, 0.0:2.0 * np.pi:50j]
    x_mesh = (np.sin(theta_mesh) * np.cos(phi_mesh)).flatten()
    y_mesh = (np.sin(theta_mesh) * np.sin(phi_mesh)).flatten()
    z_mesh = np.cos(theta_mesh).flatten()

    fig.add_trace(
        go.Mesh3d(
            x=x_mesh,
            y=y_mesh,
            z=z_mesh,
            opacity=0.12,
            color='lightgray',
            alphahull=0,
            hoverinfo='skip',
            showscale=False
        )
    )

    # Draw concentric rings at each Hamming layer
    u = np.linspace(0, 2 * np.pi, 50)
    for k in range(num_qubits + 1):
        theta = np.pi * k / num_qubits
        x_ring = np.sin(theta) * np.cos(u)
        y_ring = np.sin(theta) * np.sin(u)
        z_ring = np.full_like(u, np.cos(theta))

        fig.add_trace(
            go.Scatter3d(
                x=x_ring, y=y_ring, z=z_ring,
                mode='lines',
                line=dict(color='gray', width=1, dash='dot'),
                hoverinfo='skip',
                showlegend=False
            )
        )

    # Final layout configuration
    fig.update_layout(
        title=title,
        height=Display_Height,
        scene=dict(
            xaxis=dict(showticklabels=False, showspikes=False),
            yaxis=dict(showticklabels=False, showspikes=False),
            zaxis=dict(showticklabels=False, showspikes=False)
        ),
        margin=dict(l=0, r=0, b=0, t=40)
    )

    return fig