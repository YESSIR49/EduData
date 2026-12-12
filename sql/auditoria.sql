-- ==========================================
-- PROYECTO: EduData
-- ASIGNATURA: Mineria de Datos
-- AUDITORIA DE CALIDAD DE DATOS
-- ==========================================

USE edudata;


-- 1. CANTIDAD DE REGISTROS POR TABLA

SELECT 'Estudiantes' AS auditoria,
       COUNT(*) AS resultado
FROM estudiantes

UNION ALL

SELECT 'Situacion financiera', COUNT(*)
FROM situacion_financiera

UNION ALL

SELECT 'Rendimiento academico', COUNT(*)
FROM rendimiento_academico;


-- 2. VERIFICACION DE VALORES NULOS

SELECT 'Nulos en estudiantes' AS auditoria,
       COUNT(*) AS resultado
FROM estudiantes
WHERE edad IS NULL
   OR becario IS NULL

UNION ALL

SELECT 'Nulos en situacion financiera', COUNT(*)
FROM situacion_financiera
WHERE pagos_al_dia IS NULL
   OR deudor IS NULL

UNION ALL

SELECT 'Nulos en rendimiento academico', COUNT(*)
FROM rendimiento_academico
WHERE materias_matriculadas IS NULL
   OR materias_aprobadas IS NULL
   OR evaluaciones IS NULL
   OR promedio IS NULL
   OR resultado_academico IS NULL;


-- 3. VERIFICACION DE IDENTIFICADORES DUPLICADOS

SELECT 'Duplicados en estudiantes' AS auditoria,
       COUNT(*) - COUNT(DISTINCT id_estudiante) AS resultado
FROM estudiantes

UNION ALL

SELECT 'Duplicados en situacion financiera',
       COUNT(*) - COUNT(DISTINCT id_estudiante)
FROM situacion_financiera

UNION ALL

SELECT 'Duplicados en rendimiento academico',
       COUNT(*) - COUNT(DISTINCT id_estudiante)
FROM rendimiento_academico;


-- 4. VERIFICACION DE RANGOS VALIDOS

SELECT 'Edades incorrectas' AS auditoria,
       COUNT(*) AS resultado
FROM estudiantes
WHERE edad NOT BETWEEN 1 AND 100

UNION ALL

SELECT 'Promedios incorrectos', COUNT(*)
FROM rendimiento_academico
WHERE promedio NOT BETWEEN 0 AND 20

UNION ALL

SELECT 'Valores academicos negativos', COUNT(*)
FROM rendimiento_academico
WHERE materias_matriculadas < 0
   OR materias_aprobadas < 0
   OR evaluaciones < 0;


-- 5. VERIFICACION DE CONSISTENCIA

SELECT 'Materias aprobadas incorrectas' AS auditoria,
       COUNT(*) AS resultado
FROM rendimiento_academico
WHERE materias_aprobadas > materias_matriculadas

UNION ALL

SELECT 'Resultados academicos incorrectos', COUNT(*)
FROM rendimiento_academico
WHERE resultado_academico NOT IN (
    'Graduado', 'Abandono', 'Matriculado'
)

UNION ALL

SELECT 'Valores de becario incorrectos', COUNT(*)
FROM estudiantes
WHERE becario NOT IN (0, 1)

UNION ALL

SELECT 'Valores financieros incorrectos', COUNT(*)
FROM situacion_financiera
WHERE pagos_al_dia NOT IN (0, 1)
   OR deudor NOT IN (0, 1);


-- 6. VERIFICACION DE INTEGRIDAD REFERENCIAL

SELECT 'Estudiantes sin informacion financiera' AS auditoria,
       COUNT(*) AS resultado
FROM estudiantes AS e
LEFT JOIN situacion_financiera AS f
    ON e.id_estudiante = f.id_estudiante
WHERE f.id_estudiante IS NULL

UNION ALL

SELECT 'Estudiantes sin informacion academica', COUNT(*)
FROM estudiantes AS e
LEFT JOIN rendimiento_academico AS r
    ON e.id_estudiante = r.id_estudiante
WHERE r.id_estudiante IS NULL

UNION ALL

SELECT 'Registros financieros sin estudiante', COUNT(*)
FROM situacion_financiera AS f
LEFT JOIN estudiantes AS e
    ON f.id_estudiante = e.id_estudiante
WHERE e.id_estudiante IS NULL

UNION ALL

SELECT 'Registros academicos sin estudiante', COUNT(*)
FROM rendimiento_academico AS r
LEFT JOIN estudiantes AS e
    ON r.id_estudiante = e.id_estudiante
WHERE e.id_estudiante IS NULL;


-- 7. DISTRIBUCION DE RESULTADOS ACADEMICOS

SELECT resultado_academico,
       COUNT(*) AS estudiantes,
       ROUND(
           COUNT(*) * 100.0 /
           (SELECT COUNT(*) FROM rendimiento_academico),
           2
       ) AS porcentaje
FROM rendimiento_academico
GROUP BY resultado_academico;


-- 8. TOTAL DE ESTUDIANTES COMPLETOS

SELECT COUNT(*) AS estudiantes_completos
FROM estudiantes AS e
INNER JOIN situacion_financiera AS f
    ON e.id_estudiante = f.id_estudiante
INNER JOIN rendimiento_academico AS r
    ON e.id_estudiante = r.id_estudiante;


-- 9. REGISTROS CON ATRIBUTOS IDENTICOS

SELECT
    e.edad,
    e.becario,
    f.pagos_al_dia,
    f.deudor,
    r.materias_matriculadas,
    r.materias_aprobadas,
    r.evaluaciones,
    r.promedio,
    r.resultado_academico,
    COUNT(*) AS coincidencias
FROM estudiantes AS e
INNER JOIN situacion_financiera AS f
    ON e.id_estudiante = f.id_estudiante
INNER JOIN rendimiento_academico AS r
    ON e.id_estudiante = r.id_estudiante
GROUP BY
    e.edad,
    e.becario,
    f.pagos_al_dia,
    f.deudor,
    r.materias_matriculadas,
    r.materias_aprobadas,
    r.evaluaciones,
    r.promedio,
    r.resultado_academico
HAVING COUNT(*) > 1
ORDER BY coincidencias DESC;