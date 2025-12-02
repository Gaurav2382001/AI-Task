# src/optimizer.py
import numpy as np
from scipy.optimize import minimize
from typing import Dict

def linear_optimizer(conv_per_dollar: Dict[str, float], budget_total: float,
                     channel_min: Dict[str,float]=None, channel_max: Dict[str,float]=None):
    channels = list(conv_per_dollar.keys())
    n = len(channels)
    x0 = np.array([budget_total/n]*n)
    if channel_min is None: channel_min = {c:0.0 for c in channels}
    if channel_max is None: channel_max = {c:budget_total for c in channels}
    bounds = [(channel_min[c], channel_max[c]) for c in channels]
    def obj(x): return -np.dot(x, np.array([conv_per_dollar[c] for c in channels]))
    cons = ({'type':'ineq', 'fun': lambda x: budget_total - np.sum(x)})
    res = minimize(obj, x0, bounds=bounds, constraints=cons, method='SLSQP')
    return {channels[i]: float(max(0.0,res.x[i])) for i in range(n)}

def diminishing_returns_optimizer(channel_params: Dict[str, Dict[str,float]], budget_total: float,
                                  channel_min: Dict[str,float]=None, channel_max: Dict[str,float]=None):
    channels = list(channel_params.keys()); n=len(channels)
    x0 = np.array([budget_total/n]*n)
    if channel_min is None: channel_min = {c:0.0 for c in channels}
    if channel_max is None: channel_max = {c:budget_total for c in channels}
    bounds = [(channel_min[c], channel_max[c]) for c in channels]
    def obj(x):
        total=0.0
        for i,c in enumerate(channels):
            p=channel_params[c]; a=p.get('a',1.0); b=p.get('b',0.7)
            total += a * (x[i]**b)
        return -total
    cons = ({'type':'ineq','fun': lambda x: budget_total - np.sum(x)})
    res = minimize(obj,x0,bounds=bounds,constraints=cons,method='SLSQP')
    return {channels[i]: float(max(0.0,res.x[i])) for i in range(n)}
