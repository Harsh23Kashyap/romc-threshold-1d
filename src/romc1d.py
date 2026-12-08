"""The 1D example of arXiv 2309.10612 (Section 3) with its exact posteriors."""
import numpy as np
import scipy.stats as ss
from scipy.spatial import distance as sd

C = 0.5 - 0.5 ** 4
LEFT, RIGHT = -2.5, 2.5
Y0 = 0.0


def mean_fn(theta):
    theta = np.asarray(theta, dtype=float)
    return np.where(np.abs(theta) <= 0.5, theta ** 4, np.abs(theta) - C)


def simulator(t1, batch_size=1, random_state=None):
    # matches the paper's listing branch by branch, including its scipy call
    c = C
    if t1 < -0.5:
        y = ss.norm(loc=-t1 - c, scale=1).rvs(random_state=random_state)
    elif t1 <= 0.5:
        y = ss.norm(loc=t1 ** 4, scale=1).rvs(random_state=random_state)
    else:
        y = ss.norm(loc=t1 - c, scale=1).rvs(random_state=random_state)
    return y


def _normaliser(lik, n=100001):
    grid = np.linspace(LEFT, RIGHT, n)
    vals = lik(grid)
    return np.sum(vals) * (grid[1] - grid[0])


def true_lik(theta):
    return ss.norm.pdf(Y0, loc=mean_fn(theta), scale=1.0)


def abc_lik(theta, eps):
    """P(|f(theta) + u - y0| <= sqrt(eps)): the ROMC target when the distance is squared."""
    r = np.sqrt(eps)
    m = mean_fn(theta)
    return ss.norm.cdf(Y0 + r - m) - ss.norm.cdf(Y0 - r - m)


def make_density(lik):
    z = _normaliser(lik)

    def pdf(theta):
        theta = np.asarray(theta, dtype=float).reshape(-1)
        inside = (theta >= LEFT) & (theta <= RIGHT)
        return np.where(inside, lik(theta) / (RIGHT - LEFT), 0.0) / (z / (RIGHT - LEFT))

    return pdf


true_pdf = make_density(true_lik)


def abc_pdf(eps):
    return make_density(lambda t: abc_lik(t, eps))


def build_model():
    import elfi
    model = elfi.new_model()
    t1 = elfi.Prior("uniform", LEFT, RIGHT - LEFT, model=model)
    sim = elfi.Simulator(simulator, t1, observed=Y0, model=model)
    d = elfi.Distance("euclidean", sim, model=model)
    return d


def grid_points(step=0.1):
    # the grid compute_divergence uses for the bounds [-2.5, 2.5]
    n = int((RIGHT - LEFT) / step)
    return np.linspace(LEFT, RIGHT, n)


def js_distance(p, q):
    return float(sd.jensenshannon(p, q))


def fit_romc(n1, seed, eps):
    import elfi
    d = build_model()
    romc = elfi.ROMC(d, bounds=[(LEFT, RIGHT)], parallelize=False)
    romc.solve_problems(n1=n1, seed=seed, use_bo=False)
    romc.estimate_regions(eps_filter=eps)
    return romc


def romc_grid(romc, step=0.1):
    x = grid_points(step)[:, None]
    return np.squeeze(romc.eval_posterior(x))


def region_metrics(romc, eps, step=0.1):
    """Numbers that depend only on the fitted regions, not on unseeded sampling."""
    x = grid_points(step)
    p = romc_grid(romc, step)
    js_truth = js_distance(p, true_pdf(x))
    js_abc = js_distance(p, abc_pdf(eps)(x))
    return {
        "n_regions": int(len(romc.posterior.regions)),
        "js_distance_truth": js_truth,
        "js_divergence_truth": js_truth ** 2,
        "js_distance_abc_eps": js_abc,
        "post_at_0": float(np.squeeze(romc.eval_posterior(np.array([[0.0]])))),
        "unnorm_post_at_0": float(np.squeeze(romc.eval_unnorm_posterior(np.array([[0.0]])))),
    }
