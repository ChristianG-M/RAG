# Seguridad y cumplimiento

## Certificaciones

Nimbus Cloud cuenta con las certificaciones SOC 2 Tipo II e ISO 27001. La
plataforma cumple además con el RGPD (GDPR) para clientes en la Unión Europea.
La certificación SOC 2 se renueva anualmente y el reporte está disponible bajo
acuerdo de confidencialidad para clientes de los planes Team y Enterprise.

## Cifrado

- **En tránsito**: todo el tráfico usa TLS 1.3.
- **En reposo**: los datos se cifran con AES-256. Las claves se gestionan
  mediante un KMS y se rotan automáticamente cada 90 días.

## Control de acceso

Nimbus admite autenticación multifactor (MFA) obligatoria a nivel de
organización. Los planes Enterprise pueden integrar inicio de sesión único
(SSO) vía SAML 2.0 con proveedores como Okta, Azure AD y Google Workspace.

El control de acceso basado en roles (RBAC) define tres roles predefinidos:
Visor, Editor y Administrador. Los planes Enterprise pueden crear roles
personalizados con permisos granulares por proyecto.

## Aislamiento de datos

Cada proyecto se ejecuta en un espacio lógicamente aislado. Los clientes
Enterprise pueden solicitar una región dedicada con aislamiento de cómputo
físico, sujeta a costo adicional.
