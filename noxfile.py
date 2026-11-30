"""
Run "nox -s unittests" to run the unit tests.
See the nox documentation for more information: https://nox.thea.codes/en/stable/index.html
"""

from pathlib import Path

import nox


@nox.session()
def unittests(session):
    session.install("-e", ".[test]")
    session.install("pytest-xdist")
    session.run_install("pip", "freeze")
    session.run("pytest", "-n", "auto", *session.posargs)


@nox.session()
def oldestdeps(session):
    session.install("-e", ".[test]")
    session.install("pytest-xdist")

    # run with minimum dependencies
    session.install("minimum_dependencies")
    tmp_path = Path(session.create_tmp()) / "requirements-min.txt"
    session.run_install(
        "minimum_dependencies", "stpipe", "--filename", str(tmp_path), silent=True
    )
    session.install("-r", str(tmp_path))

    session.run_install("pip", "freeze")
    session.run("pytest", "-n", "auto", "-p", "no:asdf_schema_tester")


@nox.session()
def coverage(session):
    session.install("-e", ".[test]")
    session.install("pytest-xdist")

    # include datamodels to run all tests
    session.install("stdatamodels", "roman_datamodels")

    # include coverage
    session.install("pytest-cov")

    session.run_install("pip", "freeze")
    session.run(
        "pytest",
        "-n",
        "auto",
        "--cov-report=xml",
        "--cov-report=term-missing",
        "--cov-config=pyproject.toml",
        "--cov=stpipe",
    )


@nox.session()
@nox.parametrize("package", ["jwst", "romancal"])
def downstream(session, package):
    session.run_install(
        "git", "clone", f"https://github.com/spacetelescope/{package}.git"
    )
    session.install("-e", f"{package}[test]")
    session.install("-e", ".")
    server_name = "roman" if package == "romancal" else package
    env = {
        "CRDS_SERVER_URL": f"https://{server_name}-crds.stsci.edu",
    }
    session.run_install("python", "-c", "import os; print(os.environ)")
    session.run_install("pip", "freeze")
    session.run("pytest", package, *session.posargs, env=env)


@nox.session()
def devdeps(session):
    session.install("-e", ".[test]")
    session.install("pytest-xdist")
    session.install("-r", "requirements-dev.txt")
    session.run_install("pip", "freeze")
    session.run("pytest", "-n", "auto", *session.posargs)
