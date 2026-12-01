import request from 'supertest';
import { app } from '../src/app';
import { taskStore } from '../src/taskStore';

beforeEach(() => taskStore.reset());
const register = async () => {
    const result = await request(app)
        .post('/api/auth/register')
        .send({ email: 'student@example.com', password: 'Password123!' })
        .expect(201);
    return result.body.token as string;
};
describe('Task Manager API', () => {
    it('reports health and Prometheus metrics', async () => {
        await request(app)
            .get('/health')
            .expect(200)
            .expect('Content-Type', /json/);
        await request(app)
            .get('/metrics')
            .expect(200)
            .expect('Content-Type', /text\/plain/);
    });
    it('registers and logs in a user', async () => {
        await request(app)
            .post('/api/auth/register')
            .send({ email: 'user@example.com', password: 'Password123!' })
            .expect(201);
        const login = await request(app)
            .post('/api/auth/login')
            .send({ email: 'user@example.com', password: 'Password123!' })
            .expect(200);
        expect(login.body.token).toBeTruthy();
    });
    it('protects tasks and persists a task lifecycle per user', async () => {
        await request(app).get('/api/tasks').expect(401);
        const token = await register();
        const auth = { authorization: `Bearer ${token}` };
        const created = await request(app)
            .post('/api/tasks')
            .set(auth)
            .send({ title: 'Deploy safely' })
            .expect(201);
        const listed = await request(app).get('/api/tasks').set(auth).expect(200);
        expect(listed.body).toEqual([
            expect.objectContaining({ id: created.body.id }),
        ]);
        await request(app)
            .put(`/api/tasks/${created.body.id}`)
            .set(auth)
            .send({ status: 'done' })
            .expect(200)
            .expect({ ...created.body, status: 'done' });
        await request(app)
            .delete(`/api/tasks/${created.body.id}`)
            .set(auth)
            .expect(204);
    });
    it('rejects invalid registration and task input', async () => {
        await request(app)
            .post('/api/auth/register')
            .send({ email: 'bad', password: 'short' })
            .expect(400);
        const token = await register();
        await request(app)
            .post('/api/tasks')
            .set({ authorization: `Bearer ${token}` })
            .send({ title: '' })
            .expect(400);
    });
});
