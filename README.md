
# DetectMate Performance

Library to run high performance operations in DetectMate. It combines C++ functionality with [`Polars`](https://pola.rs/) DataFrames.


## Installation

[`CMake`](https://cmake.org/) allows to build the C++ code:

```bash
sudo apt-get install cmake
```

Intall python dependencies:

```bash
pip install uv
uv sync
prek install
```

Compile the code, make sure that all unit tests are green:

```bash
sh compile.sh
```

To run the C++ and Python unit tests:

```bash
pytest
```

### To do a local instalation in a different venv

```bash
uv pip install --no-cache-dir <directory_detectmateperformance>
```

## Code example


```python
import detectmateperformance as matep


dataset = {
    "name": "AIT - Audit",
    "path_temp": "data/audit_templates.txt",
    "path_logs": "data/audit.log",
    "regex": r"type=(?P<Type>\w+) msg=audit\((?P<Time>[^:]+):(?P<Serial>\d+)\): (?P<Content>.*)"
}


results = matep.metrics.evaluate(
    logs=dataset["path_logs"],
    ground_templates=dataset["path_temp"],
    templates=dataset["path_temp"],
    regex=dataset["regex"]
)

print(results)  # {'PA': 1.0, 'NED': 1.0, 'TS': 1.0, 'GA': 1.0, 'FR': 1.0}

```

## Cross-repo checks

Pull requests here run the Ecosystem check from [DetectMateWorkspace](https://github.com/ait-detectmate/DetectMateWorkspace): it tests Performance together with the Library's and the Service's test suites. If a change needs a matching PR in another DetectMate repo, pair them with a line in the PR body, for example `Depends-On: ait-detectmate/DetectMateLibrary#123`. Every push to `development` starts the DetectMateWorkspace lock advance, which records the combination of repo commits that passes together.
