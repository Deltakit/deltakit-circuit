# (c) Copyright Riverlane 2020-2025.
import warnings

import deltakit_stim as stim
import pytest

import deltakit_circuit as sp


def test_deltakit_circuit_produces_stim_files_with_coordinates_at_start_of_file_if_qubits_are_defined_with_coordinates():
    deltakit_circuit_circuit = sp.Circuit()
    deltakit_circuit_circuit.append_layers(
        [
            sp.GateLayer(sp.gates.X(sp.Coordinate(0, 0))),
            sp.GateLayer(sp.gates.CX(sp.Coordinate(0, 0), sp.Coordinate(1, 0))),
            sp.GateLayer(sp.gates.MZ(sp.Coordinate(1, 0))),
        ]
    )
    assert str(deltakit_circuit_circuit.as_stim_circuit()).startswith(
        "QUBIT_COORDS(1, 0) 0\nQUBIT_COORDS(0, 0) 1\n"
    )


def test_from_stim_circuit_with_coordinates_on_some_qubits_warns_and_uses_integer_identifiers():
    stim_circuit = stim.Circuit(
        "QUBIT_COORDS(0, 0) 0\nR 0 1\nX_ERROR(0.1) 0 1\nM 0 1\n"
        "DETECTOR rec[-1]\nDETECTOR rec[-2]"
    )
    with pytest.warns(UserWarning, match=r"Qubits \[1\] have no QUBIT_COORDS"):
        circuit = sp.Circuit.from_stim_circuit(stim_circuit)
    assert {qubit.unique_identifier for qubit in circuit.qubits} == {0, 1}
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert circuit.as_detector_error_model() == stim_circuit.detector_error_model()


def test_from_stim_circuit_detects_qubits_without_coordinates_inside_repeat_blocks():
    stim_circuit = stim.Circuit(
        "QUBIT_COORDS(0, 0) 0\nR 0\nREPEAT 2 {\n    X 1\n}\nM 0"
    )
    with pytest.warns(UserWarning, match=r"Qubits \[1\] have no QUBIT_COORDS"):
        sp.Circuit.from_stim_circuit(stim_circuit)


def test_from_stim_circuit_keeps_coordinates_when_every_used_qubit_has_them():
    # Qubit 1 has no coordinates but is not used, as in Stim's generated
    # rotated surface code, so the coordinates are kept and nothing is warned.
    stim_circuit = stim.Circuit(
        "QUBIT_COORDS(0, 0) 0\nQUBIT_COORDS(2, 0) 2\nR 0 2\nM 0 2"
    )
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        circuit = sp.Circuit.from_stim_circuit(stim_circuit)
    assert {qubit.unique_identifier for qubit in circuit.qubits} == {
        sp.Coordinate(0, 0),
        sp.Coordinate(2, 0),
    }
