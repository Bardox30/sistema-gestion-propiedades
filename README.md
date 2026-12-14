# Sistema de Gestión de Propiedades (SGP)

Diseño de una plataforma web para administrar un portafolio inmobiliario: alquileres,
contratos, créditos hipotecarios, gastos, documentos, litigios y evaluación de nuevas
inversiones. Reemplaza hojas de cálculo dispersas.

> **Estado: solo diseño.** El sistema está especificado por completo, pero todavía no se
> ha construido. Este repositorio también incluye un script ya usado en producción para
> pasar estados de cuenta BCP a la hoja de administración actual.

## Contenido

| Ruta | Qué es |
|---|---|
| [`docs/01-arquitectura.md`](docs/01-arquitectura.md) | Visión, stack, seguridad y modelo de datos (36 tablas) |
| [`docs/02-especificacion-funcional.md`](docs/02-especificacion-funcional.md) | Reglas de negocio, flujos, estados automáticos, alertas, fórmulas y casos de borde |
| [`docs/03-especificacion-tecnica.md`](docs/03-especificacion-tecnica.md) | API REST, bot de documentos, reportes PDF, pantallas, seguridad y notificaciones |
| [`docs/04-guia-construccion-claude-code.md`](docs/04-guia-construccion-claude-code.md) | Construcción en 16 módulos con prompts para Claude Code |
| [`scripts/eecc-bcp-a-sheets/`](scripts/eecc-bcp-a-sheets/) | Script que convierte estados de cuenta BCP (PDF) en CSV para Google Sheets |

## Arquitectura prevista

| Capa | Tecnología |
|---|---|
| Base de datos | PostgreSQL (auditoría por triggers, bajas lógicas) |
| Backend | Python + FastAPI, JWT con roles admin / gestor / lectura / bot |
| Frontend | React como PWA (web y móvil) |
| Automatización | Bot que captura documentos desde Gmail y extractos bancarios |
| Notificaciones | WhatsApp (alertas críticas) y push PWA |
| Infraestructura | Servidor en casa (PC o Raspberry Pi 4), Nginx + SSL + DuckDNS |
| Respaldos | Nocturnos, cifrados, a Google Drive, con historial de 30 días |

Módulos funcionales: propiedades y edificios, contratos e inquilinos, pagos y mora,
gastos, créditos hipotecarios con prepagos, flujo de caja y proyección a 36 meses,
evaluación de inversiones con simulador y score, expediente documental y litigios.

## Relación con otros proyectos

El sistema de finanzas personales (`finanzas-personales`) ya implementa la lectura
conciliada de estados BCP en PDF con pruebas. Si se construye el SGP, conviene
reutilizar ese lector en lugar del script de `scripts/`.

## Licencia

[MIT](LICENSE)
