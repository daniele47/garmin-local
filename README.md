# python project to manage garmin devices locally

This project aims to replace garmin connect for data visualization, using garmin devices `.fit` files.

## how to build

- enter into repository top level directory, and execute the following commands from there
- use `direnv` or run `source .envrc` manually to automatically initialize venv 

## TODO

- remove all cumulative stats, since those break with timezone changes, and in general aren't really ideal
    - figure out a way to detect if first activity event of the day is the count until then (this is needed to know if first calories/step/distance are truly new, or just cumulative from prev file)
        - you can probably use `duration_minutes`? i think it's always present on data that represents totals for the file or prior to the file
- make Dict a proper class, with an enforcment check making sure it respects the structure it is expected to have (split 1 dict x type, and rename to `ActivityPayload`, `CoursePayload`, ...)

