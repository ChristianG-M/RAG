# Nimbus Cloud — Visión general

Nimbus Cloud es una plataforma SaaS de orquestación de datos que permite a los
equipos ingerir, transformar y servir datos en tiempo casi real sin administrar
infraestructura. Está dirigida a equipos de datos, ingeniería y analítica.

## Componentes principales

- **Nimbus Ingest**: conectores gestionados para más de 120 fuentes (bases de
  datos, APIs, colas de mensajes y almacenamiento de objetos).
- **Nimbus Flow**: motor de transformación basado en SQL y Python con ejecución
  incremental.
- **Nimbus Serve**: capa de publicación que expone tablas y vistas como APIs REST
  y endpoints para BI.

## Regiones disponibles

Nimbus Cloud opera en cuatro regiones: Norteamérica (us-east, us-west),
Europa (eu-central) y Latinoamérica (latam-south). Los datos de un proyecto
permanecen en la región seleccionada al crearlo y no se replican fuera de ella
salvo configuración explícita de recuperación ante desastres.

## Modelo de responsabilidad compartida

Nimbus administra el cómputo, el escalado y los parches de seguridad de la
plataforma. El cliente es responsable de la calidad de sus datos, el control de
acceso a nivel de proyecto y la rotación de sus credenciales.
