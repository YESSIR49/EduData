-- ==========================================
-- PROYECTO: EduData
-- ASIGNATURA: Minería de Datos
-- UNIVERSIDAD: ULEAM - Extensión El Carmen
-- MOTOR: MariaDB
-- PERIODO: 2026-2
-- ==========================================


-- 1. CREACION DE LA BASE DE DATOS

CREATE DATABASE IF NOT EXISTS edudata
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE edudata;


-- 2. TABLA ESTUDIANTES

CREATE TABLE IF NOT EXISTS estudiantes (
    id_estudiante INT AUTO_INCREMENT PRIMARY KEY,
    edad INT NOT NULL,
    becario TINYINT NOT NULL,

    CONSTRAINT chk_edad
        CHECK (edad BETWEEN 1 AND 100),

    CONSTRAINT chk_becario
        CHECK (becario IN (0, 1))
) ENGINE=InnoDB;


-- 3. TABLA SITUACION FINANCIERA

CREATE TABLE IF NOT EXISTS situacion_financiera (
    id_estudiante INT PRIMARY KEY,
    pagos_al_dia TINYINT NOT NULL,
    deudor TINYINT NOT NULL,

    CONSTRAINT chk_pagos
        CHECK (pagos_al_dia IN (0, 1)),

    CONSTRAINT chk_deudor
        CHECK (deudor IN (0, 1)),

    CONSTRAINT fk_financiera_estudiante
        FOREIGN KEY (id_estudiante)
        REFERENCES estudiantes(id_estudiante)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB;


-- 4. TABLA RENDIMIENTO ACADEMICO

CREATE TABLE IF NOT EXISTS rendimiento_academico (
    id_estudiante INT PRIMARY KEY,
    materias_matriculadas INT NOT NULL,
    materias_aprobadas INT NOT NULL,
    evaluaciones INT NOT NULL,
    promedio DECIMAL(10,6) NOT NULL,
    resultado_academico VARCHAR(20) NOT NULL,

    CONSTRAINT chk_matriculadas
        CHECK (materias_matriculadas >= 0),

    CONSTRAINT chk_aprobadas
        CHECK (
            materias_aprobadas >= 0
            AND materias_aprobadas <= materias_matriculadas
        ),

    CONSTRAINT chk_evaluaciones
        CHECK (evaluaciones >= 0),

    CONSTRAINT chk_promedio
        CHECK (promedio BETWEEN 0 AND 20),

    CONSTRAINT chk_resultado
        CHECK (
            resultado_academico IN (
                'Graduado',
                'Abandono',
                'Matriculado'
            )
        ),

    CONSTRAINT fk_academico_estudiante
        FOREIGN KEY (id_estudiante)
        REFERENCES estudiantes(id_estudiante)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB;