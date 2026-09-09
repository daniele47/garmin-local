# python project to manage garmin devices locally

## how to build

- enter into repository top level directory, and execute the following commands from there
- use `direnv` or run `source .envrc` manually to automatically initialize venv 

## ideas

AGGREGATE STATS:
    - mostly already computed in .fit files
    - compute missing:
        - min/max elevation: just min/max elevation from records
        - moving time = time - #records with speed = 0.0
        - for run/walk/idle -> use splits with `split_type = rwd_run/walk/stand`

## todo

.FIT FILE CREATORS
- gpx -> `Courses .fit` file converter (even better if with road indications too!) 
- coords -> `Location .fit` file creator

## useful

- `fitfile` pip library to parse fit files. idk if this is better then garmin sdk tho
