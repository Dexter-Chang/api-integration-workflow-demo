[繁體中文](README.md) | English

# API Integration Workflow Demo

Update order status automatically when a payment callback arrives, and let your team know on Slack, so nobody has to watch orders by hand.

A compact portfolio demo that shows how I build backend workflows for API integrations, payment callbacks, status tracking, and notifications.

**Live Demo:** [Demo URL](https://api-integration-workflow-demo.whotiger.com/)

> This repository is published for portfolio review and client evaluation.
> It is a demo, not a full production package.
> Production deployment, hardening, and client-specific implementation are provided as paid work.


![Demo Preview](docs/demo-preview.gif)

## What This Demo Shows

- API integration workflow design
- Payment callback handling
- Status tracking logic
- Slack notification flow
- A working backend demo clients can review

## How It Works

1. An order request comes in through the API and starts an ECPay test-environment (stage) checkout.
2. ECPay sends a payment callback, and its CheckMacValue signature is verified.
3. The event and its status are saved in SQLite, so the payment status page stays correct after a reload.
4. Once payment is confirmed, an optional Slack notification is sent.

## Typical Client Use Cases

- Payment or checkout workflow demo
- Third-party callback / webhook integration
- Order or status synchronization flow
- Internal notification workflow after a successful event

## Commercial Work

If you need a production-ready version, custom business rules, or deployment support, I provide that separately as paid client work.
