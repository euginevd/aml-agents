"""The workflow that runs every alert the same way (spec Application 1, 9 and 10).

statemachine.asl.json is the Step Functions definition. Each Task is a Lambda step in steps.py. local.py runs the
same definition in process, so the tests walk the real states, retries and catches against the stubs.
"""
