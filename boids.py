import numpy as np

FORCES = [0.5,0.01,10.0,1.0,1.5]

def create_position_matrix(triangles):
    positions = [[t.pos[0], t.pos[1]] for t in triangles]
    return np.array(positions)


def calculate_adj_matrix(positions):
    reversed_positions = positions[:, np.newaxis, :]
    adj_matrix = positions - reversed_positions
    return adj_matrix


def calculate_mask_flock(adj_matrix, VISION):
    pow_dis = adj_matrix**2
    sq_dist = np.sum(pow_dis, axis=2)
    np.fill_diagonal(sq_dist, np.inf)
    dist_mask = sq_dist < VISION**2
    return dist_mask


def calculate_avg_v(mask, velocities):
    seen_v = mask @ velocities
    neighbours_count = np.sum(mask, axis=1)[:, np.newaxis] + 1e-5
    avg_v = np.divide(seen_v, neighbours_count)
    return avg_v - velocities


def calculate_avg_pos(mask, positions):
    seen_pos = mask @ positions
    neighbours_count = np.sum(mask, axis=1)[:, np.newaxis] + 1e-5
    avg_pos = np.divide(seen_pos, neighbours_count)
    return avg_pos - positions


def calculate_avg_dist_flock(mask, diffs, adj_matrix):
    sq_distances = np.sum(adj_matrix**2, axis=2)
    safe_sq_distances = np.where(sq_distances == 0, 1, sq_distances)
    separation_matrix = diffs / safe_sq_distances[:, :, np.newaxis]
    sep_force = np.sum(-separation_matrix * mask[:, :, np.newaxis], axis=1)
    return sep_force


def calculate_avg_dist_obs(tri_positions, obs_positions, obs_rad, VISION=500):
    if len(obs_positions) == 0:
        return np.zeros((len(tri_positions), 2))

    pos_difs = tri_positions[:, np.newaxis, :] - obs_positions[np.newaxis, :, :]
    center_distances = np.linalg.norm(pos_difs, axis=2)
    center_distances_safe = np.clip(center_distances, 0.001, np.inf)

    unit_dirs = pos_difs / center_distances_safe[:, :, np.newaxis]

    surface_distances = center_distances - obs_rad[np.newaxis, :]
    surface_distances_safe = np.clip(surface_distances, 1.0, np.inf)

    mask = (surface_distances < VISION)[:, :, np.newaxis]

    # Inverse-distance repulsion force vector pointing away from circle center
    repulsion_magnitude = 500.0 / (surface_distances_safe ** 1.5)
    repulsion_vectors = unit_dirs * repulsion_magnitude[:, :, np.newaxis] * mask

    return np.sum(repulsion_vectors, axis=1)


def calculate_bounds_avoidence(positions, width, height, margin=200):
    forces = np.zeros_like(positions)

    dist_left = positions[:, 0]
    dist_right = width - positions[:, 0]
    dist_top = positions[:, 1]
    dist_bottom = height - positions[:, 1]

    ratio_left = np.clip((margin - dist_left) / margin, 0.0, 1.0)
    ratio_right = np.clip((margin - dist_right) / margin, 0.0, 1.0)
    ratio_top = np.clip((margin - dist_top) / margin, 0.0, 1.0)
    ratio_bottom = np.clip((margin - dist_bottom) / margin, 0.0, 1.0)

    force_left = (3 * ratio_left**2 - 2 * ratio_left**3) * 4.0
    force_right = (3 * ratio_right**2 - 2 * ratio_right**3) * 4.0
    force_top = (3 * ratio_top**2 - 2 * ratio_top**3) * 4.0
    force_bottom = (3 * ratio_bottom**2 - 2 * ratio_bottom**3) * 4.0

    forces[:, 0] += force_left - force_right
    forces[:, 1] += force_top - force_bottom

    return forces


def update_flock(triangles, circles, vision_radius, forces, win_width=1500, win_height=1000, margin=200):
    if not triangles:
        return

    velocities = np.array([t.v for t in triangles])
    positions = create_position_matrix(triangles)
    obs_positions = np.array([np.array(circle.pos) + circle.radius for circle in circles]) if circles else np.empty((0, 2))
    obs_rad = np.array([circle.radius for circle in circles]) if circles else np.empty((0,))

    adj_matrix = calculate_adj_matrix(positions)
    mask = calculate_mask_flock(adj_matrix, vision_radius)

    avg_v = calculate_avg_v(mask, velocities)
    avg_pos = calculate_avg_pos(mask, positions)
    avg_dist_flock = calculate_avg_dist_flock(mask, adj_matrix, adj_matrix)
    avg_dist_obs = calculate_avg_dist_obs(positions, obs_positions, obs_rad, vision_radius)
    bounds_avoidence = calculate_bounds_avoidence(positions, win_width, win_height, margin)

    for ind, triangle in enumerate(triangles):
        triangle.update_forces(
            circles,
            avg_v[ind],
            avg_pos[ind],
            avg_dist_flock[ind],
            avg_dist_obs[ind],
            bounds_avoidence[ind],
            forces,
            win_width=win_width,
            win_height=win_height,
        )
