import multiprocessing

from garmin_local.cli import main

if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
