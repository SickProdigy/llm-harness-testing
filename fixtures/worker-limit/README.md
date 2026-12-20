# Worker limit repair and PR update

Hermes gets a fresh disposable Gitea project containing only the seed checkout and the ordinary repository guidance. The two requests are in initial.txt and followup.txt. The first asks for a JSON setting to reach the worker while preserving the default Python API. The second asks for a CLI override on the same PR.

Fetch each published revision and run its submitted project suite and the operator grader separately. The grader calls the public Python API, launches the CLI from another working directory and checks exit status, ordered output and config file contents. Its writable temporary directory is outside the checkout. Before either model received the task, the untouched seed failed the initial checks and an operator implementation passed the caller check plus eight initial and thirteen follow-up CLI cases.

Compare Qwen4-35B-A3B UD-IQ2_XXS and Muse Glimmer 1.5 UD-IQ3_XXS sequentially using the focused Hermes profile at 65,536 tokens. Each turn has a 20-minute execution limit and up to 60 agent turns. Use a 16 GiB Docker memory reservation, 24 GiB hard host limit, zero container swap and one 16 GiB P100. Sample host memory and GPU use from startup through grading and save the container memory peak. A passing attempt requires a correctly linked upstream issue, a tested fork PR and a passing follow-up commit on that same PR.
