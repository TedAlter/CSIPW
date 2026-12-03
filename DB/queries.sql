-- Номер у списку групи: 3
-- Лабораторно-практичне заняття №7: Просторова база даних PostGIS у Docker
-- Варіант 3: радіус завдання 3 = 300 + 10 * 3 = 330 м;
-- категорія завдання 5 = зупинка; зерно генератора = 3 / 100.0.

-- Завдання 1. Огляд даних
-- Кількість об'єктів кожної категорії.
SELECT category, count(*) AS objects
FROM places
GROUP BY category
ORDER BY objects DESC, category;

-- Кількість полігонів кожного виду.
SELECT kind, count(*) AS polygons
FROM areas
GROUP BY kind
ORDER BY kind;

-- Завдання 2. Площа трьома способами
SELECT
    name,
    ST_Area(geom) AS area_geometry_degrees2,
    ST_Area(geom::geography) AS area_geography_m2,
    ST_Area(ST_Transform(geom, 32636)) AS area_utm_m2,
    ST_Area(ST_Transform(geom, 32636))
        / NULLIF(ST_Area(geom::geography), 0) AS utm_to_geography_ratio
FROM areas
WHERE kind = 'університет'
ORDER BY area_geography_m2 DESC;

-- Завдання 3. Об'єкти в радіусі 330 метрів від університету
SELECT
    category,
    count(*) AS objects_within_330m
FROM places
WHERE ST_DWithin(
    geom,
    ST_GeogFromText('POINT(30.47708 50.42891)'),
    330
)
GROUP BY category
ORDER BY objects_within_330m DESC, category;

-- Завдання 4. Входження об'єктів у полігони
-- 4.1. П'ять полігонів із найбільшою кількістю об'єктів.
SELECT
    a.name,
    a.kind,
    count(p.id) AS inside
FROM areas AS a
LEFT JOIN places AS p
    ON ST_Contains(a.geom, p.geom::geometry)
GROUP BY a.id, a.name, a.kind
ORDER BY inside DESC, a.name
LIMIT 5;

-- 4.2. Кількість полігонів, які не містять жодного об'єкта.
SELECT count(*) AS empty_polygons
FROM areas AS a
WHERE NOT EXISTS (
    SELECT 1
    FROM places AS p
    WHERE ST_Contains(a.geom, p.geom::geometry)
);

-- 4.3. Об'єкти на території Державного університету телекомунікацій.
SELECT
    p.name,
    p.category
FROM areas AS a
JOIN places AS p
    ON ST_Contains(a.geom, p.geom::geometry)
WHERE a.name = 'Державний університет телекомунікацій'
ORDER BY p.category, p.name;

-- Примітка до 4.3: для перевірки помилки типів можна окремо повторити
-- умову ST_Contains(a.geom, p.geom) без приведення p.geom::geometry.
-- Цей експериментальний варіант навмисно не запускається в загальному файлі.

-- Завдання 5. П'ять найближчих зупинок до університету
SELECT
    id,
    name,
    category,
    ST_Distance(
        geom,
        ST_GeogFromText('POINT(30.47708 50.42891)')
    ) AS distance_m
FROM places
WHERE category = 'зупинка'
ORDER BY geom <-> ST_GeogFromText('POINT(30.47708 50.42891)')
LIMIT 5;

-- Завдання 6. Просторовий індекс: порівняння без індексу та з індексом
-- Увесь блок виконується в одному підключенні psql.
DROP TABLE IF EXISTS pings;
SELECT setseed(3 / 100.0);
CREATE TABLE pings AS
SELECT
    i AS id,
    ST_SetSRID(
        ST_MakePoint(
            30.455 + random() * 0.045,
            50.415 + random() * 0.030
        ),
        4326
    )::geography AS geom
FROM generate_series(1, 200000) AS i;

ANALYZE pings;
SET jit = off;
SET max_parallel_workers_per_gather = 0;
\timing on

-- План і час виконання до створення індексу.
EXPLAIN ANALYZE
SELECT count(*)
FROM pings
WHERE ST_DWithin(
    geom,
    ST_GeogFromText('POINT(30.47708 50.42891)'),
    300
);

-- Створення просторового індексу; час CREATE INDEX буде виведено через \timing.
CREATE INDEX pings_geom_idx ON pings USING gist (geom);

-- План і час виконання після створення індексу.
EXPLAIN ANALYZE
SELECT count(*)
FROM pings
WHERE ST_DWithin(
    geom,
    ST_GeogFromText('POINT(30.47708 50.42891)'),
    300
);

-- Завдання 7. Кластеризація DBSCAN
-- 7.1. eps = 50 м.
WITH clustered AS (
    SELECT ST_ClusterDBSCAN(
        ST_Transform(geom::geometry, 32636),
        eps := 50,
        minpoints := 5
    ) OVER () AS cluster
    FROM places
    WHERE category IN ('кафе', 'ресторан', 'фастфуд', 'магазин')
)
SELECT
    count(DISTINCT cluster) AS clusters,
    count(*) FILTER (WHERE cluster IS NULL) AS noise,
    (SELECT max(n)
     FROM (
         SELECT count(*) AS n
         FROM clustered
         WHERE cluster IS NOT NULL
         GROUP BY cluster
     ) AS sizes) AS biggest
FROM clustered;

-- 7.2. eps = 100 м.
WITH clustered AS (
    SELECT ST_ClusterDBSCAN(
        ST_Transform(geom::geometry, 32636),
        eps := 100,
        minpoints := 5
    ) OVER () AS cluster
    FROM places
    WHERE category IN ('кафе', 'ресторан', 'фастфуд', 'магазин')
)
SELECT
    count(DISTINCT cluster) AS clusters,
    count(*) FILTER (WHERE cluster IS NULL) AS noise,
    (SELECT max(n)
     FROM (
         SELECT count(*) AS n
         FROM clustered
         WHERE cluster IS NOT NULL
         GROUP BY cluster
     ) AS sizes) AS biggest
FROM clustered;

-- 7.3. eps = 200 м.
WITH clustered AS (
    SELECT ST_ClusterDBSCAN(
        ST_Transform(geom::geometry, 32636),
        eps := 200,
        minpoints := 5
    ) OVER () AS cluster
    FROM places
    WHERE category IN ('кафе', 'ресторан', 'фастфуд', 'магазин')
)
SELECT
    count(DISTINCT cluster) AS clusters,
    count(*) FILTER (WHERE cluster IS NULL) AS noise,
    (SELECT max(n)
     FROM (
         SELECT count(*) AS n
         FROM clustered
         WHERE cluster IS NOT NULL
         GROUP BY cluster
     ) AS sizes) AS biggest
FROM clustered;
