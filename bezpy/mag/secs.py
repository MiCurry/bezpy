import numpy as np
from pysecs import SECS

EARTH_RADIUS = 6371e3

def calculate_SECS(secs : SECS, 
                   B : np.ndarray,
                   obs_xy : np.ndarray, 
                   pred_xy : np.ndarray,
                   J=False):
    """
    Calculate SECS output magnetic field
    
    secs:          
    B shape:       (ntimes, nobs, 3 (Bx By Bz)) or
                   (ntimes, nobs, 6 (Bx By Bz Varx Vary Varz))
                   input B observations, and optionally variances
                   
    obs_xy shape:  (nobs, 2 (lat, lon))
                   input location of B observations
                   
    pred_xy shape: (npred, 2 (lat, lon))
                   desired output locations
    
    J:             (Boolean) 
                   if True, calculate current densities, default is False
    """
    if obs_xy.shape[0] != B.shape[1]:
        raise ValueError(f"Number of observation points [{obs_xy.shape[0]}] "
                         f"doesn't match B input [{B.shape[1]}]")
        
    obs_lat_lon_r = np.zeros((len(obs_xy), 3))
    obs_lat_lon_r[:, 0] = obs_xy[:, 0]
    obs_lat_lon_r[:, 1] = obs_xy[:, 1]
    obs_lat_lon_r[:, 2] = EARTH_RADIUS
    
    if B.shape[2] == 3:
        # observation error standard deviation is 1nT
        obs_std = np.ones(B.shape)
        # Don't include Z component in fits for now
        print("Here we are")
        #obs_std[:, :, 2] = np.inf
                
    elif B.shape[2] == 6:
        # use observation errors passed with B
        print("Here we are 2 ")
        obs_std = B[:, :, 3:]
        B = B[:, :, :3]
        
    else:
        raise ValueError("Observations should have 3 (BxByBz) or 6 (BxByBzVxVyVz) elements")

    # Filter out observatories with any NaNs
    nan_obs = np.any(np.isnan(B), axis=(0, 2))

    print('Nan obs:', nan_obs)
    B = B[:, ~nan_obs, :]
    obs_std = obs_std[:, ~nan_obs, :]

    print('Obs std shape: ', obs_std.shape)
    obs_lat_lon_r = obs_lat_lon_r[~nan_obs, :]
    #obs_std[:,:,2] = np.inf    
    
    # specify prediction points
    pred_lat_lon_r = np.zeros((len(pred_xy), 3))
    pred_lat_lon_r[:, 0] = pred_xy[:, 0]
    pred_lat_lon_r[:, 1] = pred_xy[:, 1]
    pred_lat_lon_r[:, 2] = EARTH_RADIUS

    print('B Shape before calling secs.fit', B.shape) 

    # fit secs to data
    secs.fit(obs_loc=obs_lat_lon_r, obs_B=B,
             obs_std=obs_std, epsilon=0.05)
    
    # predict at desired locations
    B_pred = secs.predict_B(pred_lat_lon_r)
    if J:
        J_pred = secs.predict_J(pred_lat_lon_r + [[0, 0, 110000]])
    
    if J:
        return B_pred, J_pred
    else:
        return B_pred