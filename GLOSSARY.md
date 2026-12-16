# JALA Agent Plugins

## 9Router JALA

This context distinguishes the model route exposed by JALA's gateway from the Codex connection and plugin capability that use it.

**Codex provider**:
The connection Codex uses to send inference requests to a model service. It is distinct from the gateway model alias selected for a request.

**Codex provider setup**:
Configuration that directs Codex's own inference requests to the JALA 9Router gateway. It is independent of the 9router capability skills' API requests.

**Gateway model alias**:
The name exposed by the hosted JALA 9Router for a model route. It identifies a model choice available to a client, independently of the connection the client uses to reach the gateway.

**Plugin skill model**:
The model a 9router capability skill selects for its own API request. It is independent of the model configured for Codex itself.

## App Store Connect

**App Store Connect API key**:
A key pair issued by App Store Connect to authorize REST API requests. The key type and assigned role determine which API resources and actions it can access.

**App Store Connect API operation**:
An operation identified by its HTTP method and endpoint in Apple's App Store Connect API documentation.

**High-impact write**:
An App Store Connect API operation that deletes or revokes a resource, changes submission or release state, changes pricing or availability, or changes user access. It requires confirmation before execution.

**In-App Purchase key**:
A key pair issued for App Store Server API access, paired with its own Key ID and Issuer ID. It is distinct from a reporting API connection.

**Individual API key**:
An API key associated with one App Store Connect user; it follows that user's roles and app access, but cannot access Sales and Finance reports.

**Server API profile**:
A named connection for an app's individual purchase and refund evidence, identified by its bundle ID and Apple app ID.

**Team API key**:
An API key with an assigned role that can access all apps in its App Store Connect team.

**Verified transaction**:
An Apple-signed transaction whose signature, certificate trust, bundle ID, and environment have been checked.

## Felix Agent

**Active Felix Codex connection**:
The Felix connection selected to answer Codex's own inference requests. It is separate from the connection explicitly selected for a plugin API operation.

**API Contact**:
A contact represented by an API-channel identity; it is distinct from the Felix Owner.

**Built-in Felix skill**:
A skill supplied with Felix that the Owner cannot change.

**Custom Felix skill**:
A separately authored skill added to a Felix installation.

**Felix Agents API**:
The Felix interface through which an API Contact discovers Felix, maintains conversations, and requests work under that contact's permissions.

**Felix API session**:
A persistent conversation owned by an API Contact, containing its inputs and Felix's work history.

**Felix API turn**:
One execution within a Felix API session, with its own progress and outcome.

**Felix connection**:
A named association with one Felix installation, used by this harness to communicate as an API Contact. Multiple connections can represent different installations or contacts.

**Felix Owner**:
The person who controls a Felix installation and its protected capabilities.

## Google Play Console

**Play Console account profile**:
A named connection between an authorization identity and a Play developer account. The identity can be a Play Console user or service account.

**Play Console API action**:
An operation-specific typed tool corresponding to one operation in an official Play Console developer API.

**Play Console developer API**:
An official Google API for managing apps and related data in a Play developer account.

**Play Console edit**:
A group of app changes staged for a Play developer account; the changes take effect when the edit is committed.

**Play Console edit commit**:
The action that applies a staged Play Console edit. It requires confirmation before execution.

**Play Console high-impact write**:
A direct operation that deletes a resource, changes user access or app signing, changes price or availability, refunds a purchase, or cancels a purchase or subscription. It requires confirmation before execution.

**Play Console service account**:
A Google Cloud service identity added to a Play developer account and granted Play Console permissions.

**Play Console user**:
A Google Account user with access to a Play developer account; API actions inherit that user's Play Console permissions.

## JALA App

**JALA App plugin**:
An installable Codex and Claude Code plugin for JALA users to work with their authorized data in production. It includes its own JALA App skill and the complete, unchanged set of audited farm workflow and resource references from the Felix JALA App skill.

**Sensitive JALA action**:
A delete, JALA credit charge, separate message or publication, destructive rebuild, or other operation explicitly marked for confirmation in a JALA App reference.

## Metabase JALA

**JALA Metabase instance**:
The shared JALA Metabase deployment at `https://metabase.jala.tech`.

**Metabase content**:
Saved questions, dashboards, and collections in Metabase.

**Metabase MCP connection**:
An OAuth-authenticated client connection to the instance’s built-in MCP endpoint at `/api/metabase-mcp`. Tool calls run as the signed-in Metabase user and follow that user’s Metabase permissions and the instance’s MCP tool access settings.

## Microsoft Office–Codex Bridge

**Codex bridge**:
A local service connecting an Office Add-in to a Codex conversation so Codex can work with the active Office document.
_Avoid_: Office plugin, when referring to the service between Office and Codex

**Connected Office document**:
An open Excel workbook or Word document that has an active connection from its Office Add-in to the Codex bridge.
_Avoid_: active document, when several documents can be connected

**Office action**:
A request to inspect or change the active Excel workbook or Word document through the Office Add-in.

**Office Add-in**:
A Microsoft Office extension whose user interface is a web application hosted by an Office client.
_Avoid_: Codex plugin, when referring to the component loaded inside Excel or Word

## Odoo JALA Web

**Browser demonstration**:
A trainer's walkthrough of an Odoo procedure. The agent knows only the browser states it explicitly inspects and the explanations the trainer supplies; a demonstration does not imply continuous observation.

**Learned workflow skill**:
A reusable procedure produced from a trainer's teaching for that trainer's personal use.

**Trainer**:
The person teaching the agent an Odoo procedure through explanation and browser demonstrations.

## OpenCode

**OpenCode plugin**:
An installable package for OpenCode hosts, defined by a TypeScript entry point loaded by OpenCode. It is distinct from an Agent Plugin, which is defined by a declarative manifest.
_Avoid_: Agent Plugin, when referring to the TypeScript package

**OpenCode-compatible plugin**:
An Agent Plugin usable from OpenCode through its skills and MCP servers, without an OpenCode plugin package.
_Avoid_: OpenCode plugin, when referring to skills-and-MCP exposure

## Packaging

**Host**:
Codex, Claude Code, or OpenCode — one of the three agent harnesses this repository packages Agent Plugins for.

**Selected host**:
A host for which an Agent Plugin is intentionally provided. An Agent Plugin need not select every host; a host it does not select is an explicit exclusion, not missing packaging.

## Scheduler

**Scheduled continuation**:
A saved prompt and recurring schedule for continuing an existing agent session in Codex, Claude, or OpenCode.

**Scheduled occurrence**:
A time at which a scheduled continuation is due.

**Target session**:
The existing Codex, Claude, or OpenCode conversation that a scheduled continuation resumes, identified by its agent type and session ID.

## Tableu Site Plugin

**Browser-session connection**:
A verified origin/site binding and expiring session/XSRF pair captured after
browser login, saved in the native OS secret store for script requests. Saved
Tableau sessions are selected by the actual site content URL using `--site`.

**Native draft**:
The editor's versioned flow document, including its Loom graph and display
metadata. Saving a draft and publishing a flow are separate actions.

**Numeric Tableau ID and LUID**:
Separate identifier namespaces: internal RPCs often use numeric IDs; public REST,
data and editor routes often use UUID LUIDs. They are not interchangeable.

**Prep flow**:
A Tableau workflow with input, transformation and output steps. Reading or
previewing a flow does not imply running its published output steps.

**Tableau project**:
A folder organizing site content such as flows, workbooks and datasources. The
initial request's “catalogs” refers to these folders; database/table Catalog
metadata is a separate capability.
