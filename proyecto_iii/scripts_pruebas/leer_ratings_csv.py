"""
Esta file se usara para analizar y ver el csv de ratings
"""

import pandas as pd

ratings = pd.read_csv("data/raw/ratings.csv")

print("Dimensiones:", ratings.shape)
print("\nColumnas:")
print(ratings.columns.tolist())

print("\nPrimeras filas:")
print(ratings.head())

print("\nTipos de datos:")
print(ratings.dtypes)

# Número de valoraciones por usuario
ratings_per_user = ratings.groupby("user_id")["book_id"].count()

print("\nEstadísticas de valoraciones por usuario:")
print(ratings_per_user.describe())

print("\nUsuarios con al menos 10 valoraciones:")
print((ratings_per_user >= 10).sum())

print("\nUsuarios con al menos 20 valoraciones:")
print((ratings_per_user >= 20).sum())

# Comprobar coincidencia entre ratings y catálogo
books = pd.read_csv("data/processed/books_master.csv")

rating_book_ids = set(ratings["book_id"].unique())
catalog_book_ids = set(books["book_id"].unique())

common_ids = rating_book_ids & catalog_book_ids

print("\nComprobación de libros:")
print("Libros distintos en ratings:", len(rating_book_ids))
print("Libros distintos en catálogo:", len(catalog_book_ids))
print("Libros coincidentes:", len(common_ids))
print("Libros de ratings que no están en catálogo:", len(rating_book_ids - catalog_book_ids))

print("\nDistribución de valoraciones:")
print(ratings["rating"].value_counts().sort_index())

print("\nPorcentaje de cada valoración:")
print(
    ratings["rating"]
    .value_counts(normalize=True)
    .sort_index()
    .mul(100)
    .round(2)
)

"""
$ python -m scripts_pruebas.leer_ratings_csv
Dimensiones: (5976479, 3)

Columnas:
['user_id', 'book_id', 'rating']

Primeras filas:
   user_id  book_id  rating
0        1      258       5
1        2     4081       4
2        2      260       5
3        2     9296       5
4        2     2318       3

Tipos de datos:
user_id    int64
book_id    int64
rating     int64
dtype: object

Estadísticas de valoraciones por usuario:
count    53424.000000
mean       111.868804
std         26.071224
min         19.000000
25%         96.000000
50%        111.000000
75%        128.000000
max        200.000000
Name: book_id, dtype: float64

Usuarios con al menos 10 valoraciones:
53424

Usuarios con al menos 20 valoraciones:
53423

Comprobación de libros:
Libros distintos en ratings: 10000
Libros distintos en catálogo: 10000
Libros coincidentes: 10000
Libros de ratings que no están en catálogo: 0

Distribución de valoraciones:
rating
1     124195
2     359257
3    1370916
4    2139018
5    1983093
Name: count, dtype: int64

Porcentaje de cada valoración:
rating
1     2.08
2     6.01
3    22.94
4    35.79
5    33.18
Name: proportion, dtype: float64
"""