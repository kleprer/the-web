import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import BoardSelection from '../../pages/BoardSelection';
import { apiService } from '../../services/api';

jest.mock('react-router-dom', () => ({ useNavigate: () => jest.fn() }));
jest.mock('../../context/AuthContext', () => ({ useAuth: () => ({ user: { id: 3 } }) }));
jest.mock('../../components/Navbar', () => () => null);
jest.mock('../../components/SEOMeta', () => () => null);
jest.mock('../../services/api', () => ({ apiService: {
  getInvestigations: jest.fn(), getArchivedInvestigations: jest.fn(),
  archiveInvestigation: jest.fn(), restoreInvestigation: jest.fn(),
} }));
const api = apiService as jest.Mocked<typeof apiService>;
const row = { id: 17, title: 'Закупка автобусов', description: 'Контракт № 17',
  user_id: 3, created_at: '2026-11-30T12:00:00' };

beforeEach(() => { jest.resetAllMocks(); });

test('US-10: archive, reopen list and restore from the screen', async () => {
  let archived = false;
  api.getInvestigations.mockImplementation(async () => archived ? [] : [row]);
  api.getArchivedInvestigations.mockImplementation(async () => archived ? [row] : []);
  api.archiveInvestigation.mockImplementation(async () => { archived = true; });
  api.restoreInvestigation.mockImplementation(async () => { archived = false; });
  render(<BoardSelection />);
  fireEvent.click(await screen.findByRole('button', { name: 'В архив' }));
  await screen.findByText('Нет активных расследований');
  expect(api.archiveInvestigation).toHaveBeenCalledWith(17);
  fireEvent.click(screen.getByRole('button', { name: 'Архив' }));
  await screen.findByRole('button', { name: 'Восстановить' });
  fireEvent.click(screen.getByRole('button', { name: 'Обновить список' }));
  fireEvent.click(await screen.findByRole('button', { name: 'Восстановить' }));
  await screen.findByText('Архив пуст');
  expect(api.restoreInvestigation).toHaveBeenCalledWith(17);
  fireEvent.click(screen.getByRole('button', { name: 'Активные' }));
  await screen.findByRole('button', { name: 'Закупка автобусов' });
});

test('rejected archive shows an error and keeps the investigation', async () => {
  api.getInvestigations.mockResolvedValue([row]);
  api.archiveInvestigation.mockRejectedValue(new Error('404'));
  render(<BoardSelection />);
  fireEvent.click(await screen.findByRole('button', { name: 'В архив' }));
  await screen.findByRole('alert');
  expect(screen.getByRole('button', { name: 'Закупка автобусов' })).toBeTruthy();
  await waitFor(() => expect(api.archiveInvestigation).toHaveBeenCalledTimes(1));
});
