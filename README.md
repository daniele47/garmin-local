# python project to manage garmin devices data locally

NOTE: this isn't intended as a garmin connect replacement, only a way to aggregate garmin device data locally

# how to build

- enter into repository top level directory, and execute the following commands from there
- use `direnv` or run `source .envrc` manually to automatically initialize venv 

# ideas

AGGREGATE STATS:
    - mostly already computed in .fit files
    - compute missing:
        - min/max elevation: just min/max elevation from records
        - moving time = time - #records with speed = 0.0
        - for run/walk/idle -> use splits with `split_type = rwd_run/walk/stand`
