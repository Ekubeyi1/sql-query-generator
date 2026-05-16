"""Translate natural-language questions into SQL using the Claude API."""

import anthropic
import config

# Full Sakila schema used as a cached system prompt prefix.
# Placing cache_control here means every request reuses this large block
# without re-paying full input-token cost after the first call.
SAKILA_SCHEMA = """
You are an expert MySQL database assistant working with the Sakila sample database.
Your job is to convert the user's plain-English question into a valid MySQL SELECT query.

Rules:
- Return ONLY the raw SQL query — no markdown fences, no explanation, no commentary.
- Use only tables and columns that exist in the schema below.
- Always qualify column names with their table name or alias when a JOIN is present.
- Prefer readable aliases (e.g. f for film, c for customer).
- Never use DROP, DELETE, INSERT, UPDATE, TRUNCATE, or any DDL/DML statement.
- If the question cannot be answered with the available schema, return exactly:
    ERROR: Cannot answer this question with the Sakila schema.

==== SAKILA SCHEMA ====

TABLE actor (
  actor_id    SMALLINT UNSIGNED  PRIMARY KEY,
  first_name  VARCHAR(45),
  last_name   VARCHAR(45),
  last_update TIMESTAMP
)

TABLE address (
  address_id  SMALLINT UNSIGNED  PRIMARY KEY,
  address     VARCHAR(50),
  address2    VARCHAR(50),
  district    VARCHAR(20),
  city_id     SMALLINT UNSIGNED,  -- FK → city.city_id
  postal_code VARCHAR(10),
  phone       VARCHAR(20),
  last_update TIMESTAMP
)

TABLE category (
  category_id TINYINT UNSIGNED  PRIMARY KEY,
  name        VARCHAR(25),
  last_update TIMESTAMP
)

TABLE city (
  city_id     SMALLINT UNSIGNED  PRIMARY KEY,
  city        VARCHAR(50),
  country_id  SMALLINT UNSIGNED,  -- FK → country.country_id
  last_update TIMESTAMP
)

TABLE country (
  country_id  SMALLINT UNSIGNED  PRIMARY KEY,
  country     VARCHAR(50),
  last_update TIMESTAMP
)

TABLE customer (
  customer_id SMALLINT UNSIGNED  PRIMARY KEY,
  store_id    TINYINT UNSIGNED,   -- FK → store.store_id
  first_name  VARCHAR(45),
  last_name   VARCHAR(45),
  email       VARCHAR(50),
  address_id  SMALLINT UNSIGNED,  -- FK → address.address_id
  active      TINYINT(1),
  create_date DATETIME,
  last_update TIMESTAMP
)

TABLE film (
  film_id          SMALLINT UNSIGNED  PRIMARY KEY,
  title            VARCHAR(128),
  description      TEXT,
  release_year     YEAR,
  language_id      TINYINT UNSIGNED,  -- FK → language.language_id
  rental_duration  TINYINT UNSIGNED,
  rental_rate      DECIMAL(4,2),
  length           SMALLINT UNSIGNED,  -- minutes
  replacement_cost DECIMAL(5,2),
  rating           ENUM('G','PG','PG-13','R','NC-17'),
  special_features SET('Trailers','Commentaries','Deleted Scenes','Behind the Scenes'),
  last_update      TIMESTAMP
)

TABLE film_actor (
  actor_id    SMALLINT UNSIGNED,  -- FK → actor.actor_id
  film_id     SMALLINT UNSIGNED,  -- FK → film.film_id
  last_update TIMESTAMP,
  PRIMARY KEY (actor_id, film_id)
)

TABLE film_category (
  film_id     SMALLINT UNSIGNED,  -- FK → film.film_id
  category_id TINYINT UNSIGNED,   -- FK → category.category_id
  last_update TIMESTAMP,
  PRIMARY KEY (film_id, category_id)
)

TABLE film_text (
  film_id     SMALLINT,  -- mirrors film.film_id
  title       VARCHAR(255),
  description TEXT
)

TABLE inventory (
  inventory_id MEDIUMINT UNSIGNED  PRIMARY KEY,
  film_id      SMALLINT UNSIGNED,  -- FK → film.film_id
  store_id     TINYINT UNSIGNED,   -- FK → store.store_id
  last_update  TIMESTAMP
)

TABLE language (
  language_id TINYINT UNSIGNED  PRIMARY KEY,
  name        CHAR(20),
  last_update TIMESTAMP
)

TABLE payment (
  payment_id   SMALLINT UNSIGNED  PRIMARY KEY,
  customer_id  SMALLINT UNSIGNED,  -- FK → customer.customer_id
  staff_id     TINYINT UNSIGNED,   -- FK → staff.staff_id
  rental_id    INT,                -- FK → rental.rental_id
  amount       DECIMAL(5,2),
  payment_date DATETIME,
  last_update  TIMESTAMP
)

TABLE rental (
  rental_id    INT            PRIMARY KEY,
  rental_date  DATETIME,
  inventory_id MEDIUMINT UNSIGNED,  -- FK → inventory.inventory_id
  customer_id  SMALLINT UNSIGNED,   -- FK → customer.customer_id
  return_date  DATETIME,
  staff_id     TINYINT UNSIGNED,    -- FK → staff.staff_id
  last_update  TIMESTAMP
)

TABLE staff (
  staff_id    TINYINT UNSIGNED  PRIMARY KEY,
  first_name  VARCHAR(45),
  last_name   VARCHAR(45),
  address_id  SMALLINT UNSIGNED,  -- FK → address.address_id
  email       VARCHAR(50),
  store_id    TINYINT UNSIGNED,   -- FK → store.store_id
  active      TINYINT(1),
  username    VARCHAR(16),
  password    VARCHAR(40),
  last_update TIMESTAMP
)

TABLE store (
  store_id         TINYINT UNSIGNED  PRIMARY KEY,
  manager_staff_id TINYINT UNSIGNED,  -- FK → staff.staff_id
  address_id       SMALLINT UNSIGNED,  -- FK → address.address_id
  last_update      TIMESTAMP
)
"""

# Stable system prompt for the schema context — marked for caching.
SYSTEM_PROMPT = [
    {
        "type": "text",
        "text": SAKILA_SCHEMA,
        "cache_control": {"type": "ephemeral"},
    }
]


def generate_sql(question: str) -> str:
    """Send *question* to Claude and return the generated SQL string."""
    client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)

    response = client.messages.create(
        model="claude-opus-4-7",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": question}],
    )

    sql = response.content[0].text.strip()
    return sql
