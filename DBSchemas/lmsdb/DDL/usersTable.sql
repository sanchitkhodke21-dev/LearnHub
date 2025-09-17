-- Active: 1757696656409@@150.241.244.115@5432@lmsdb
-- Create a sample "users" table in PostgreSQL
CREATE TABLE users_temp (
    user_id SERIAL PRIMARY KEY,          -- Auto-incrementing ID
    first_name VARCHAR(50) NOT NULL,     -- First name of the user
    last_name VARCHAR(50) NOT NULL,      -- Last name of the user
    email VARCHAR(100) UNIQUE NOT NULL,  -- Unique email
    date_of_birth DATE,                  -- Optional DOB
    created_at TIMESTAMP DEFAULT NOW()   -- Record creation time
);

--- Next statements