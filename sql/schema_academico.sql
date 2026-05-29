DROP TABLE IF EXISTS matriculas;
DROP TABLE IF EXISTS asignaturas;
DROP TABLE IF EXISTS alumnos;
DROP TABLE IF EXISTS profesores;

CREATE TABLE profesores (
    profesor_id SERIAL PRIMARY KEY,
    nombre TEXT NOT NULL
);

CREATE TABLE alumnos (
    alumno_id SERIAL PRIMARY KEY,
    nombre TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
);

CREATE TABLE asignaturas (
    asignatura_id SERIAL PRIMARY KEY,
    nombre TEXT NOT NULL,
    profesor_id INTEGER NOT NULL REFERENCES profesores(profesor_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

CREATE TABLE matriculas (
    alumno_id INTEGER NOT NULL REFERENCES alumnos(alumno_id)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    asignatura_id INTEGER NOT NULL REFERENCES asignaturas(asignatura_id)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (alumno_id, asignatura_id)
);

CREATE INDEX idx_asignaturas_profesor_id ON asignaturas(profesor_id);
CREATE INDEX idx_matriculas_alumno_id ON matriculas(alumno_id);
CREATE INDEX idx_matriculas_asignatura_id ON matriculas(asignatura_id);
