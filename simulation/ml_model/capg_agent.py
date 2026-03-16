import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import random

# Set random seed for reproducibility
torch.manual_seed(0)
np.random.seed(0)
random.seed(0)

class ActorNetwork(nn.Module):
    def __init__(self, input_dim, output_dim, hidden_dim=64):
        super(ActorNetwork, self).__init__()
        self.fc = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, output_dim),
            nn.Tanh()  # Outputs in range [-1, 1]
        )

    def forward(self, state):
        return self.fc(state)

class CriticNetwork(nn.Module):
    def __init__(self, input_dim, hidden_dim=64):
        super(CriticNetwork, self).__init__()
        self.fc = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, 1)
        )

    def forward(self, state_action):
        return self.fc(state_action)

class CAPGAgent:
    def __init__(self, state_dim=2, action_dim=2, gamma=0.99, tau=0.01, lr=0.001):
        self.gamma = gamma
        self.tau = tau

        self.actor = ActorNetwork(state_dim, action_dim)
        self.critic = CriticNetwork(state_dim + action_dim)

        self.target_actor = ActorNetwork(state_dim, action_dim)
        self.target_critic = CriticNetwork(state_dim + action_dim)

        # Initialize target weights to match actor/critic
        self.target_actor.load_state_dict(self.actor.state_dict())
        self.target_critic.load_state_dict(self.critic.state_dict())

        self.actor_optimizer = optim.Adam(self.actor.parameters(), lr=lr)
        self.critic_optimizer = optim.Adam(self.critic.parameters(), lr=lr)

        self.loss_fn = nn.MSELoss()

    def select_action(self, state):
        state_tensor = torch.FloatTensor(state)
        action = self.actor(state_tensor).detach().numpy()
        # Scale to desired ADRC param range
        xi1 = 200 + action[0] * 100  # Range: [100, 300]
        xi2 = 10 + action[1] * 20    # Range: [ -10, 30 ]
        return np.clip(xi1, 100, 300), np.clip(xi2, 0, 50)

    def train(self, state, action, reward, next_state):
        state = torch.FloatTensor(state)
        next_state = torch.FloatTensor(next_state)
        action = torch.FloatTensor(action)
        reward = torch.FloatTensor([reward])

        # Update critic
        next_action = self.target_actor(next_state)
        target_q = self.target_critic(torch.cat([next_state, next_action], dim=0))
        y = reward + self.gamma * target_q
        current_q = self.critic(torch.cat([state, action], dim=0))

        critic_loss = self.loss_fn(current_q, y.detach())
        self.critic_optimizer.zero_grad()
        critic_loss.backward()
        self.critic_optimizer.step()

        # Update actor
        predicted_action = self.actor(state)
        actor_loss = -self.critic(torch.cat([state, predicted_action], dim=0)).mean()
        self.actor_optimizer.zero_grad()
        actor_loss.backward()
        self.actor_optimizer.step()

        # Soft update target networks
        self._soft_update(self.target_actor, self.actor)
        self._soft_update(self.target_critic, self.critic)

    def _soft_update(self, target, source):
        for target_param, param in zip(target.parameters(), source.parameters()):
            target_param.data.copy_(self.tau * param.data + (1.0 - self.tau) * target_param.data)