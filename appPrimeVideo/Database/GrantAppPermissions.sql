-- Ejecutar como dueño de la base (por ejemplo, postgres) dentro de primevideodb.
-- Permite a la aplicación crear el esquema Identity/Favoritos y consultar el catálogo.
GRANT USAGE, CREATE ON SCHEMA public TO admin;

GRANT SELECT ON TABLE
    public.content,
    public.person,
    public.genre,
    public.country,
    public.content_person,
    public.content_genre,
    public.content_country
TO admin;
