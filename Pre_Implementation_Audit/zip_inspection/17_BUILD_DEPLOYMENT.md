# Build and Deployment (Technology Neutral)

**Project:** Bridgeline Global Logistics Pvt Ltd — BGL Freight & Fuel Management

**Status:** Source-grounded requirement/reference; implementation state explicitly identified. **Platform / language independent.**

## Release pipeline
Pick platform/framework → restore dependencies → compile/package → embed assets/templates/fonts → app startup → calculation smoke test → PDF/Email generation → Windows/OS printer verification → data migration and backup → signed release → installer or portable artifact → acceptance evidence.

## Current Python build reference
From the folder containing actual `BUILD_EXE_WINDOWS.bat`, on Windows run script. Current PyInstaller script targets folder and standalone builds under `dist`; it bundles Final PDF and Email modules but installs `weasyprint` separately from `requirements.txt` (check environment reproducibility). Command launch from a parent directory causes `CommandNotFoundException`.

## Safety
Never delete all `*.exe` from all drives blindly. Clean only known project `build`, `dist`, `dist_singlefile` with backup. Do not treat output EXE presence as tested functionality. Windows installer/signing, printer, COM and network dependencies require separate validation.
