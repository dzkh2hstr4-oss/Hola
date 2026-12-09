# Costes y servicios necesarios (presupuesto < 100 €)

> Precios orientativos a diciembre de 2026. **Compruébalos en la web de cada proveedor antes de contratar**: cambian con frecuencia.

## Servicios elegidos

| Necesidad | Servicio recomendado | Coste | Alternativa |
| --- | --- | --- | --- |
| Alojamiento web + HTTPS + CDN | **Netlify** (plan gratuito) | 0 € | Cloudflare Pages (gratis), GitHub Pages (gratis, sin formularios) |
| Formularios (contacto y lista de espera) | **Netlify Forms** (incluido; límite mensual de envíos en el plan gratuito) | 0 € | Formspree (plan gratuito) |
| Dominio `.com` | Cloudflare Registrar, Namecheap, Porkbun… | ≈ 10–15 €/año | `.ai` cuesta bastante más (≈ 70–90 €/año): no recomendado al inicio |
| Pago, IVA internacional y entrega del archivo | **Lemon Squeezy** (*merchant of record*: calcula y liquida el IVA de cada país) | Sin cuota fija; comisión por venta (aprox. 5 % + 0,50 $) | Gumroad (también MoR), Stripe Payment Links (comisión menor, pero tú gestionas el IVA/OSS) |
| Email profesional | Reenvío gratuito (ImprovMX o el del registrador) o Zoho Mail Free | 0 € | Google Workspace / Microsoft 365 (≈ 6 €/mes) |
| Newsletter / lista de espera | Brevo o MailerLite (planes gratuitos) | 0 € | Exportar CSV de Netlify Forms y enviar manualmente |
| Analítica (opcional) | Ninguna al principio, o Plausible | 0 € / ≈ 9 €/mes | Cloudflare Web Analytics (gratis, sin cookies) |
| Diseño de redes | Canva Free / Figma Free | 0 € | — |
| Grabación de demos | OBS Studio | 0 € | — |
| IA para crear contenido | Versiones gratuitas de asistentes de IA | 0 € | Plan de pago (≈ 20 €/mes) solo si se usa a diario |
| Código y versiones | GitHub (este repositorio) | 0 € | — |

## Presupuesto del primer año

| Concepto | Importe |
| --- | --- |
| Dominio .com (1 año) | ≈ 12 € |
| Hosting, formularios, pasarela, email, newsletter | 0 € (planes gratuitos) |
| Reserva para imprevistos / revisión de textos legales con plantilla profesional | ≈ 40 € |
| Reserva para pruebas (p. ej. una compra real de prueba + devolución) | ≈ 20 € |
| **Total estimado** | **≈ 72 €** |

Las comisiones de la pasarela solo se pagan cuando hay ventas.

## Fuera del presupuesto, pero importante

- **Alta fiscal.** Para vender de forma habitual en España necesitas estar dado de alta como autónomo o tener una sociedad (cuota de autónomos con tarifa reducida para nuevas altas, consulta las condiciones vigentes). Aunque Lemon Squeezy liquide el IVA como *merchant of record*, **los ingresos que te transfiere deben declararse**. Habla con una gestoría antes de activar la venta.
- **Revisión legal.** Las páginas de privacidad, términos y devoluciones son una base sólida, pero conviene que las revise un profesional.
- **Marca registrada.** Antes de invertir en la marca, busca «NEXORA» en la OEPM y la EUIPO (tasas de registro aparte del presupuesto).

## Qué falta para empezar a vender (checklist)

- [ ] Comprar el dominio y conectarlo a Netlify.
- [ ] Rellenar `LEGAL_OWNER_NAME`, `LEGAL_TAX_ID`, `LEGAL_ADDRESS` y `CONTACT_EMAIL` en Netlify.
- [ ] Crear cuenta en Lemon Squeezy, verificar identidad y cuenta bancaria.
- [ ] Crear el producto, subir `product/dist/NEXORA-Growth-Kit-v1.0.zip`, precio 19 €.
- [ ] Copiar la URL del checkout en `CHECKOUT_URL_GROWTH_KIT` y volver a desplegar.
- [ ] Configurar la URL de retorno tras la compra (p. ej., `/es/thanks/`).
- [ ] Hacer una compra de prueba (modo test) y una real con devolución.
- [ ] Activar notificaciones de Netlify Forms por email.
