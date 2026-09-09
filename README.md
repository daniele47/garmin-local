# python project to manage garmin devices locally

This project aims to replace garmin connect for data visualization, using garmin devices `.fit` files.

## how to build

- enter into repository top level directory, and execute the following commands from there
- use `direnv` or run `source .envrc` manually to automatically initialize venv 

## TODO

- fix movement_list adding initial partial totals too (should first make sure all activity type are parsed. add after the first duplicated activity type is found!)
- make Dict a proper class, with an enforcment check making sure it respects the structure it is expected to have (split 1 dict x type, and rename to `ActivityPayload`, `CoursePayload`, ...)

