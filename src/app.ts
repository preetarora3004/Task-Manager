import express, { NextFunction, Request, Response } from 'express';
import helmet from 'helmet';
import pino from 'pino';
import pinoHttp from 'pino-http';
import client from 'prom-client';
import {
    AuthRequest,
    createUser,
    findUser,
    requireAuth,
    tokenFor,
    verifyPassword,
} from './auth';
import { taskStore } from './taskStore';
import { TaskStatus } from './types';

const logger = pino({ level: process.env.LOG_LEVEL || 'info' });
const registry = new client.Registry();
client.collectDefaultMetrics({ register: registry });
const counter = new client.Counter({
    name: 'http_requests_total',
    help: 'HTTP requests',
    labelNames: ['method', 'route', 'status'],
});
registry.registerMetric(counter);
const statuses: TaskStatus[] = ['todo', 'in_progress', 'done'];
export const app = express();
app.use(helmet({ contentSecurityPolicy: false }));
app.use(express.json({ limit: '20kb' }));
app.use(pinoHttp({ logger }));
app.use((req: Request, res: Response, next: NextFunction) => {
    res.on('finish', () =>
        counter.inc({
            method: req.method,
            route: req.route?.path || req.path,
            status: String(res.statusCode),
        }),
    );
    next();
});
app.get('/health', (_req, res) =>
    res.json({ status: 'ok', version: process.env.APP_VERSION || 'dev' }),
);
app.get('/metrics', async (_req, res) => {
    res.type(registry.contentType);
    res.send(await registry.metrics());
});
app.post('/api/auth/register', (req, res) => {
    const email =
        typeof req.body?.email === 'string' ? req.body.email.trim() : '';
    const password =
        typeof req.body?.password === 'string' ? req.body.password : '';
    if (!/^\S+@\S+\.\S+$/.test(email) || password.length < 8)
        return res
            .status(400)
            .json({ error: 'Valid email and 8+ character password required' });
    try {
        const user = createUser(email, password);
        res.status(201).json({ user, token: tokenFor(user) });
    } catch {
        res.status(409).json({ error: 'Email already registered' });
    }
});
app.post('/api/auth/login', (req, res) => {
    const email =
        typeof req.body?.email === 'string' ? req.body.email.trim() : '';
    const password =
        typeof req.body?.password === 'string' ? req.body.password : '';
    const user = findUser(email);
    if (!user || !verifyPassword(password, user.passwordHash))
        return res.status(401).json({ error: 'Invalid email or password' });
    res.json({ user: { id: user.id, email: user.email }, token: tokenFor(user) });
});
app.get('/api/tasks', requireAuth, (req: AuthRequest, res) =>
    res.json(taskStore.list(req.user!.id)),
);
app.get('/api/tasks/:id', requireAuth, (req: AuthRequest, res) => {
    const task = taskStore.get(String(req.params.id), req.user!.id);
    if (!task) return res.status(404).json({ error: 'Task not found' });
    res.json(task);
});
app.post('/api/tasks', requireAuth, (req: AuthRequest, res) => {
    const title =
        typeof req.body?.title === 'string' ? req.body.title.trim() : '';
    if (!title || title.length > 160)
        return res.status(400).json({ error: 'title must be 1-160 characters' });
    res.status(201).json(taskStore.create(title, req.user!.id));
});
app.put('/api/tasks/:id', requireAuth, (req: AuthRequest, res) => {
    const { title, status } = req.body || {};
    if (
        title !== undefined &&
        (typeof title !== 'string' || !title.trim() || title.length > 160)
    )
        return res.status(400).json({ error: 'invalid title' });
    if (status !== undefined && !statuses.includes(status))
        return res.status(400).json({ error: 'invalid status' });
    const task = taskStore.update(String(req.params.id), req.user!.id, {
        ...(title !== undefined ? { title: title.trim() } : {}),
        ...(status !== undefined ? { status } : {}),
    });
    if (!task) return res.status(404).json({ error: 'Task not found' });
    res.json(task);
});
app.delete('/api/tasks/:id', requireAuth, (req: AuthRequest, res) =>
    res
        .status(taskStore.delete(String(req.params.id), req.user!.id) ? 204 : 404)
        .send(),
);
app.use(express.static('public'));
app.use((_req, res) => res.status(404).json({ error: 'Route not found' }));
