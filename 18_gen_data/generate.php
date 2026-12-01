<?php

declare(strict_types=1);

$database = new PDO(
    'mysql:host=mysql;dbname=movie_lab;charset=utf8mb4',
    'generator',
    getenv('MYSQL_PASSWORD'),
    [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::ATTR_EMULATE_PREPARES => false],
);

$insert = $database->prepare(
    'INSERT INTO movies (title, release_year, duration_minutes) VALUES (?, ?, ?)'
);

$rowCount = 10_000;
$currentYear = (int) date('Y');
$movies = [];
for ($index = 0; $index < $rowCount; $index++) {
    $movies[] = [
        'Movie ' . bin2hex(random_bytes(6)),
        random_int(1950, $currentYear),
        random_int(60, 200),
    ];
}

$started = hrtime(true);
$database->beginTransaction();
try {
    foreach ($movies as $movie) {
        $insert->execute($movie);
    }
    $database->commit();
} catch (Throwable $error) {
    if ($database->inTransaction()) {
        $database->rollBack();
    }
    throw $error;
}

$seconds = (hrtime(true) - $started) / 1e9;
printf("Inserted rows: %d\n", $rowCount);
printf("Insertion and commit time: %.6f s\n", $seconds);
